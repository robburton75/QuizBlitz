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
 * Planning reserves the questions (cooldowns start counting from each video's scheduled date). To give them
 * back, cancel the video: EXEC video.usp_SetVideoStatus @OutputName = '...', @StatusCode = 'Cancelled'.
 */
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { validateQuiz } from '../../src/utils/validation';
import { PROJECT_ROOT, THEMES_DIR } from '../lib/content';
import { connect, readSettings } from './lib/db';

const HELP = `Usage: npm run db:export -- --start <yyyy-mm-dd> [--days 1] [--per-day 1] [--questions 3]
                         [--categories CODE,CODE] [--difficulty Easy|Medium|Hard] [--strict-difficulty]
                         [--out <folder>] [--name <batch name>]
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
      help: { type: 'boolean', default: false },
    },
  });
  if (values.help || (!values.start && !values.videos)) {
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

    /* 2. Export each video as quiz JSON, checked with the renderer's own validator. */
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

    /* 3. Manifest in the format scripts/batch-render.ts reads. */
    const manifest = {
      name: batchName,
      outputDir: path.relative(outDir, path.join(PROJECT_ROOT, 'out', 'batch', batchName)).split(path.sep).join('/'),
      config: path.relative(outDir, path.join(PROJECT_ROOT, 'config', 'video.config.json')).split(path.sep).join('/'),
      jobs,
    };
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
