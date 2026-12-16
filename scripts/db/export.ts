/**
 * Plans videos in the database and exports them as quiz JSON files plus a manifest for `npm run batch`.
 * This replaces scripts/generate-sample-batch.ts once the question bank is loaded.
 *
 *   npm run db:export -- --start 2026-12-14 --days 7 --per-day 3
 *   npm run db:export -- --start 2026-12-14 --days 7 --per-day 1 --categories GEOGRAPHY,HISTORY --questions 5
 *   npm run db:export -- --videos geography-20261214-12,history-20261214-13      re-export planned videos
 *
 * Then render:  npm run batch -- --manifest <out>/manifest.json
 * And record:   npm run db:sync -- <outputDir>/batch-report.json
 *
 * Every question is fact-checked again before its JSON is written (see database/FACTCHECK.md): questions a
 * source disagrees with are swapped for others, as set in config/factcheck.config.json. --factcheck warn|off
 * overrides the configured mode for one run; --no-factcheck is the same as --factcheck off.
 *
 * Planning reserves the questions (cooldowns start counting from each video's scheduled date). To give them
 * back, cancel the video: EXEC video.usp_SetVideoStatus @OutputName = '...', @StatusCode = 'Cancelled'.
 */
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { validateQuiz } from '../../src/utils/validation';
import { PROJECT_ROOT, THEMES_DIR } from '../lib/content';
import { connect, readSettings } from './lib/db';
import { factCheckVideos } from '../factcheck/build';
import { loadFactCheckConfig } from '../factcheck/config';
import { FactChecker } from '../factcheck/engine';
import { tally } from '../factcheck/report';

const HELP = `Usage: npm run db:export -- --stock
       npm run db:export -- --start <yyyy-mm-dd> [--days 1] [--per-day 1] [--questions 3]
                         [--categories CODE,CODE] [--difficulty Easy|Medium|Hard] [--strict-difficulty]
                         [--out <folder>] [--name <batch name>] [--factcheck enforce|warn|off] [--no-factcheck]
       npm run db:export -- --videos <outputName,outputName> [--out <folder>]`;

interface PlanRow {
  Seq: number;
  ScheduledFor: Date;
  CategoryCode: string;
  VideoId: number | null;
  OutputName: string | null;
  Error: string | null;
}

interface JsonRow {
  VideoId: number;
  OutputName: string;
  ThemeCode: string;
  ScheduledFor: Date;
  QuizJson: string;
}

const isoDate = (d: Date) => d.toISOString().slice(0, 10);

const main = async () => {
  const { values } = parseArgs({
    options: {
      stock: { type: 'boolean' },
      start: { type: 'string' },
      days: { type: 'string', default: '1' },
      'per-day': { type: 'string', default: '1' },
      questions: { type: 'string', default: '3' },
      categories: { type: 'string' },
      difficulty: { type: 'string' },
      'strict-difficulty': { type: 'boolean', default: false },
      videos: { type: 'string' },
      out: { type: 'string' },
      name: { type: 'string' },
      factcheck: { type: 'string' },
      'no-factcheck': { type: 'boolean', default: false },
      help: { type: 'boolean', default: false },
    },
  });
  if (values.help || (!values.stock && !values.start && !values.videos)) {
    console.log(HELP);
    process.exit(values.help ? 0 : 1);
  }
  if (values.start && !/^\d{4}-\d{2}-\d{2}$/.test(values.start)) throw new Error('--start must be yyyy-mm-dd');

  const batchName = values.name ?? (values.start ? `db-${values.start}` : `db-reexport-${isoDate(new Date())}`);
  const outDir = path.resolve(values.out ?? path.join(PROJECT_ROOT, 'batch', batchName));
  const quizDir = path.join(outDir, 'quizzes');

  const { sql, pool } = await connect(readSettings());
  let failures = 0;
  try {
    // Fail closed if code was updated without upgrading the database.
    await pool.request().query(`
      IF OBJECT_ID(N'content.vQuestionReadiness', N'V') IS NULL
        THROW 50123, N'Verification rules missing. Run npm run db:build before exporting.', 1;`);
    if (values.stock) {
      const stock = await pool.request().query(`
        SELECT Category = c.Code, Total = COUNT(*),
               Ready = SUM(CASE WHEN r.UseStatus = 'Ready' THEN 1 ELSE 0 END),
               Held = SUM(CASE WHEN r.UseStatus = 'Held' THEN 1 ELSE 0 END),
               Inactive = SUM(CASE WHEN r.UseStatus = 'Inactive' THEN 1 ELSE 0 END)
        FROM content.vQuestionReadiness AS r JOIN ref.Category AS c ON c.CategoryId = r.CategoryId
        GROUP BY c.Code ORDER BY Ready DESC, c.Code`);
      console.log('Question counts before scheduling and cooldowns');
      console.table(stock.recordset);
      const held = await pool.request().query(`
        SELECT Verification, Held = COUNT(*) FROM content.vQuestionReadiness
        WHERE UseStatus = 'Held' GROUP BY Verification ORDER BY Held DESC, Verification`);
      console.table(held.recordset);
      return;
    }

    /* 1. Plan new videos, or look up the ones named. */
    let videoIds: number[];
    if (values.videos) {
      const names = values.videos.split(',').map((s) => s.trim()).filter(Boolean);
      const found = await pool
        .request()
        .input('names', sql.NVarChar(sql.MAX), JSON.stringify(names))
        .query<{ VideoId: number; OutputName: string }>(
          'SELECT v.VideoId, v.OutputName FROM video.Video AS v JOIN OPENJSON(@names) AS n ON n.[value] = v.OutputName',
        );
      const missing = names.filter((n) => !found.recordset.some((r) => r.OutputName === n));
      if (missing.length) throw new Error(`Unknown video(s): ${missing.join(', ')}`);
      videoIds = found.recordset.map((r) => r.VideoId);
    } else {
      const plan = await pool
        .request()
        .input('StartDate', sql.Date, values.start)
        .input('Days', sql.Int, Number(values.days))
        .input('VideosPerDay', sql.Int, Number(values['per-day']))
        .input('QuestionCount', sql.TinyInt, Number(values.questions))
        .input('CategoryCodes', sql.VarChar(1000), values.categories ?? null)
        .input('DifficultyCode', sql.VarChar(20), values.difficulty ?? null)
        .input('AllowOtherDifficulties', sql.Bit, !values['strict-difficulty'])
        .execute<PlanRow>('video.usp_PlanSchedule');
      const rows = plan.recordset;
      for (const r of rows.filter((x) => x.Error)) {
        failures++;
        console.error(`  ${isoDate(r.ScheduledFor)} ${r.CategoryCode}: not planned - ${r.Error}`);
      }
      videoIds = rows.filter((r) => r.VideoId !== null).map((r) => r.VideoId as number);
      console.log(`Planned ${videoIds.length} of ${rows.length} video(s).`);
    }

    /* 2. Fact-check every question as of today; swap or drop the ones that fail. */
    const fcConfig = loadFactCheckConfig();
    const mode = values['no-factcheck'] ? 'off' : (values.factcheck ?? fcConfig.build.mode);
    if (!['enforce', 'warn', 'off'].includes(mode)) throw new Error('--factcheck must be enforce, warn or off');
    fcConfig.build.mode = mode as typeof fcConfig.build.mode;
    let factCheckReport: unknown = { mode };
    if (mode !== 'off' && videoIds.length) {
      console.log(`Fact-checking ${videoIds.length} video(s) (${mode})...`);
      const checker = new FactChecker(fcConfig);
      const fc = await factCheckVideos(sql, pool, checker, videoIds);
      const cancelled = new Set(fc.cancelledVideoIds);
      failures += cancelled.size;
      videoIds = videoIds.filter((id) => !cancelled.has(id));
      const statuses = fc.events.map((e) => ({ status: e.status })) as Parameters<typeof tally>[0];
      const count = (a: string) => fc.events.filter((e) => e.action === a).length;
      console.log(`  ${fc.checked} check(s): ${tally(statuses)}`);
      console.log(`  ${count('swapped')} question(s) swapped, ${count('options-replaced')} option set(s) fixed, ` +
        `${count('kept-warning')} warning(s), ${cancelled.size} video(s) dropped`);
      for (const line of checker.summary()) console.log(`  ${line}`);
      factCheckReport = { mode, checkedAt: new Date().toISOString(), ...fc };
    }

    /* 3. Export each video as quiz JSON, checked with the renderer's own validator. */
    fs.mkdirSync(quizDir, { recursive: true });
    const jobs: Array<{ outputName: string; quiz: string; theme: string }> = [];
    for (const id of videoIds) {
      const res = await pool.request().input('VideoId', sql.Int, id).execute<JsonRow>('video.usp_GetVideoJson');
      const row = res.recordset[0];
      const quiz = validateQuiz(JSON.parse(row.QuizJson), row.OutputName);
      const file = path.join(quizDir, `${row.OutputName}.json`);
      fs.writeFileSync(file, `${JSON.stringify(quiz, null, 2)}\n`);
      const themeFile = path.join(THEMES_DIR, `${row.ThemeCode}.json`);
      jobs.push({
        outputName: row.OutputName,
        quiz: path.relative(outDir, file).split(path.sep).join('/'),
        theme: fs.existsSync(themeFile) ? path.relative(outDir, themeFile).split(path.sep).join('/') : row.ThemeCode,
      });
      console.log(`  ${isoDate(row.ScheduledFor)}  ${row.OutputName}`);
    }

    /* 4. Manifest in the format scripts/batch-render.ts reads. */
    const manifest = {
      name: batchName,
      outputDir: path.relative(outDir, path.join(PROJECT_ROOT, 'out', 'batch', batchName)).split(path.sep).join('/'),
      config: path.relative(outDir, path.join(PROJECT_ROOT, 'config', 'video.config.json')).split(path.sep).join('/'),
      jobs,
    };
    fs.writeFileSync(path.join(outDir, 'factcheck-report.json'), `${JSON.stringify(factCheckReport, null, 2)}\n`);
    const manifestPath = path.join(outDir, 'manifest.json');
    fs.writeFileSync(manifestPath, `${JSON.stringify(manifest, null, 2)}\n`);
    console.log(`\nManifest: ${path.relative(process.cwd(), manifestPath)}`);
    console.log(`Render:   npm run batch -- --manifest ${path.relative(process.cwd(), manifestPath)}`);
  } finally {
    await pool.close();
  }
  process.exit(failures > 0 ? 1 : 0);
};

main().catch((err) => {
  console.error(`Export failed: ${(err as Error).message}`);
  process.exit(1);
});
