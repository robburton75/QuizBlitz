/**
 * npm run produce: question bank -> quiz templates -> rendered MP4s -> publish-ready folder, in one command.
 *
 *   npm run produce -- --start 2026-12-21 --days 7
 *   npm run produce -- --start 2026-12-21 --days 7 --formats short3,short5
 *   npm run produce -- --start 2026-12-21 --days 7 --plan-only        plan + quiz JSON only, no rendering
 *   npm run produce -- --start 2026-12-21 --days 7 --dry-run          show the slots, touch nothing
 *
 * Steps (each one safe to run again; re-running the same dates picks up where it stopped):
 *   1. Slots    config/production.config.json says which formats go out when: 3- and 5-question shorts for
 *               YouTube Shorts, TikTok, Instagram and Facebook, and a 10-question quiz for YouTube on some days.
 *   2. Select   each slot gets a video planned by video.usp_PlanVideo (cooldowns, no repeated answers, least
 *               used first). A category without enough eligible questions falls back to the next one.
 *               A slot that already has a video (from an earlier run) keeps it.
 *   3. Check    the build-time fact check swaps questions a source disagrees with (database/FACTCHECK.md).
 *   4. Fill     video.usp_GetVideoJson gives each video's quiz JSON, checked by the renderer's validator. A
 *               video the database refuses to export (e.g. a question since held for review) is cancelled,
 *               which frees its questions, and the slot is planned again.
 *   5. Render   scripts/batch-render.ts renders every video (music rotates in posting order), with resume.
 *   6. Record   each video is marked Rendered or Failed in the database (video.usp_SetVideoStatus).
 *   7. Package  out/publish/<batch>/<video>/ gets video.mp4, cover.jpg, metadata.json and one caption file
 *               per platform, and publish-queue.csv lists every post in posting order. Nothing is posted.
 *
 * Options:
 *   --start yyyy-mm-dd        first posting day (default: tomorrow)
 *   --days n                  number of days (default 7)
 *   --formats a,b             only these formats from the production config
 *   --production-config file  default config/production.config.json
 *   --config file             video config (default config/video.config.json)
 *   --name name               batch name (default produce-<start>-<days>d)
 *   --factcheck enforce|warn|off, --no-factcheck   override config/factcheck.config.json build.mode
 *   --concurrency n           Remotion tabs per render
 *   --force                   render again even if a video file already exists (e.g. after a layout change)
 *   --plan-only               stop after writing quiz JSON and the manifest
 *   --no-covers               skip the cover images
 *   --dry-run                 print the slots and exit (no database)
 */
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { renderStill, selectComposition } from '@remotion/renderer';
import type { QuizVideo } from '../../src/types';
import { buildTimeline } from '../../src/utils/timeline';
import { validateQuiz } from '../../src/utils/validation';
import { DEFAULT_CONFIG_PATH, PROJECT_ROOT, THEMES_DIR, loadThemes, resolveJob, type RenderJob } from '../lib/content';
import { COMPOSITION_ID, browserExecutable, createBundle } from '../lib/renderer';
import { connect, readSettings, type Pool, type Sql } from '../db/lib/db';
import { factCheckVideos } from '../factcheck/build';
import { loadFactCheckConfig } from '../factcheck/config';
import { FactChecker } from '../factcheck/engine';
import { PLATFORM_NAMES, answerKey, buildPosts } from './metadata';
import { DEFAULT_PRODUCTION_CONFIG, addDays, buildSlots, loadProductionConfig, videoName, type Slot } from './schedule';

interface VideoRow {
  VideoId: number;
  OutputName: string;
  Status: string;
  Category: string;
  QuestionCount: number;
}

interface SlotState {
  slot: Slot;
  video?: VideoRow;
  quiz?: QuizVideo;
  themeCode?: string;
  quizFile?: string;
  attempts: number;
  notes: string[];
  error?: string;
}

interface ReportJob {
  name: string;
  status: 'rendered' | 'skipped' | 'failed' | 'invalid' | 'pending';
  output?: string;
  videoSeconds?: number;
  music?: string;
  error?: string;
}

const rel = (p: string) => path.relative(process.cwd(), p).split(path.sep).join('/') || '.';
const posix = (from: string, to: string) => path.relative(from, to).split(path.sep).join('/');
const sqlErrorNumber = (err: unknown): number | undefined => (err as { number?: number })?.number;

/** Plan errors that mean "this category can't fill the video right now": try the next category. */
const STOCK_ERRORS = new Set([50105, 50107]);

const findSlotVideo = async (sql: Sql, pool: Pool, slotKey: string): Promise<VideoRow | undefined> => {
  const res = await pool
    .request()
    .input('pattern', sql.VarChar(110), `${slotKey}-%`)
    .query<VideoRow>(
      `SELECT VideoId, OutputName, Status, Category, QuestionCount FROM video.vVideoSummary
       WHERE OutputName LIKE @pattern AND Status <> 'Cancelled' ORDER BY VideoId DESC`,
    );
  return res.recordset[0];
};

const videoById = async (sql: Sql, pool: Pool, id: number): Promise<VideoRow> => {
  const res = await pool
    .request()
    .input('id', sql.Int, id)
    .query<VideoRow>('SELECT VideoId, OutputName, Status, Category, QuestionCount FROM video.vVideoSummary WHERE VideoId = @id');
  return res.recordset[0];
};

const nameTaken = async (sql: Sql, pool: Pool, name: string) =>
  (
    await pool
      .request()
      .input('name', sql.VarChar(100), name)
      .query<{ n: number }>('SELECT COUNT(*) AS n FROM video.vVideoSummary WHERE OutputName = @name')
  ).recordset[0].n > 0;

/** Plans a video for the slot, trying its categories in order. */
const planSlot = async (sql: Sql, pool: Pool, state: SlotState): Promise<void> => {
  const { slot } = state;
  const f = slot.formatConfig;
  const reasons: string[] = [];
  for (const category of slot.categories) {
    let attempt = state.attempts;
    let name = videoName(slot.slotKey, category, attempt);
    while (await nameTaken(sql, pool, name)) name = videoName(slot.slotKey, category, ++attempt);
    try {
      const res = await pool
        .request()
        .input('CategoryCode', sql.VarChar(50), category)
        .input('QuestionCount', sql.TinyInt, f.questions)
        .input('ScheduledFor', sql.Date, slot.date)
        .input('DifficultyCode', sql.VarChar(20), f.difficulty ?? null)
        .input('ThemeCode', sql.VarChar(50), f.theme ?? null)
        .input('OutputName', sql.VarChar(100), name)
        .input('AllowOtherDifficulties', sql.Bit, !f.strictDifficulty)
        .input('Silent', sql.Bit, true)
        .output('VideoId', sql.Int)
        .execute('video.usp_PlanVideo');
      state.video = await videoById(sql, pool, res.output.VideoId as number);
      if (category !== slot.categories[0]) state.notes.push(`planned as ${category}: ${reasons.join('; ')}`);
      return;
    } catch (err) {
      const msg = (err as Error).message;
      reasons.push(`${category} - ${msg}`);
      if (!STOCK_ERRORS.has(sqlErrorNumber(err) ?? 0)) console.error(`  ${slot.slotKey}: ${category}: ${msg}`);
    }
  }
  state.error = `No category could fill a ${f.questions}-question video on ${slot.date}. ${reasons.join(' | ')}`;
};

const cancelVideo = async (sql: Sql, pool: Pool, name: string, why: string) => {
  await pool
    .request()
    .input('OutputName', sql.VarChar(100), name)
    .input('StatusCode', sql.VarChar(20), 'Cancelled')
    .input('Notes', sql.NVarChar(1000), `npm run produce: ${why}`.slice(0, 1000))
    .execute('video.usp_SetVideoStatus');
};

const main = async () => {
  const { values } = parseArgs({
    options: {
      start: { type: 'string' },
      days: { type: 'string', default: '7' },
      formats: { type: 'string' },
      'production-config': { type: 'string' },
      config: { type: 'string' },
      name: { type: 'string' },
      factcheck: { type: 'string' },
      'no-factcheck': { type: 'boolean', default: false },
      concurrency: { type: 'string' },
      force: { type: 'boolean', default: false },
      'plan-only': { type: 'boolean', default: false },
      'no-covers': { type: 'boolean', default: false },
      'dry-run': { type: 'boolean', default: false },
      help: { type: 'boolean', default: false },
    },
  });
  if (values.help) {
    console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]);
    return;
  }

  const start = values.start ?? addDays(new Date().toISOString().slice(0, 10), 1);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(start) || Number.isNaN(Date.parse(start))) throw new Error('--start must be yyyy-mm-dd');
  const days = Number(values.days);
  if (!Number.isInteger(days) || days < 1 || days > 62) throw new Error('--days must be 1-62');
  if (values.concurrency && !/^\d+$/.test(values.concurrency)) throw new Error('--concurrency must be a whole number');

  const production = loadProductionConfig(values['production-config'] ? path.resolve(values['production-config']) : DEFAULT_PRODUCTION_CONFIG);
  const videoConfigPath = values.config ? path.resolve(values.config) : DEFAULT_CONFIG_PATH;
  const formats = values.formats?.split(',').map((s) => s.trim()).filter(Boolean);
  const slots = buildSlots(production, { start, days, formats });

  const batchName = values.name ?? `produce-${start}-${days}d`;
  const workDir = path.join(PROJECT_ROOT, 'batch', batchName);
  const renderDir = path.join(PROJECT_ROOT, 'out', 'batch', batchName);
  const publishDir = path.join(PROJECT_ROOT, 'out', 'publish', batchName);

  console.log(`${slots.length} video slot(s), ${start} + ${days} day(s), times in ${production.timezone}:`);
  for (const s of slots) console.log(`  ${s.date} ${s.time}  ${s.slotKey.padEnd(20)} ${s.formatConfig.questions}q  first choice ${s.categories[0]}  -> ${s.formatConfig.platforms.join(', ')}`);
  if (values['dry-run'] || !slots.length) return;

  const { sql, pool } = await connect(readSettings());
  const states: SlotState[] = slots.map((slot) => ({ slot, attempts: 1, notes: [] }));
  try {
    /* 2-4. Select, check, fill. A slot whose video can't be exported is cancelled and planned once more. */
    const fcConfig = loadFactCheckConfig();
    const mode = values['no-factcheck'] ? 'off' : (values.factcheck ?? fcConfig.build.mode);
    if (!['enforce', 'warn', 'off'].includes(mode)) throw new Error('--factcheck must be enforce, warn or off');
    fcConfig.build.mode = mode as typeof fcConfig.build.mode;
    const checker = mode === 'off' ? null : new FactChecker(fcConfig);
    const factCheckLog: unknown[] = [];

    fs.mkdirSync(path.join(workDir, 'quizzes'), { recursive: true });
    for (let round = 1; round <= 2; round++) {
      const todo = states.filter((s) => !s.quiz && !s.error);
      if (!todo.length) break;
      if (round > 1) console.log(`\nPlanning ${todo.length} replacement(s)...`);
      else console.log('\nSelecting questions...');

      // Categories each date already has (from earlier slots), so a fallback doesn't double up a day.
      const dayCategories = new Map<string, Set<string>>();
      for (const s of states) {
        if (!s.video) continue;
        const set = dayCategories.get(s.slot.date) ?? new Set<string>();
        set.add(s.video.Category);
        dayCategories.set(s.slot.date, set);
      }
      for (const s of todo) {
        if (!s.video) s.video = await findSlotVideo(sql, pool, s.slot.slotKey);
        const used = dayCategories.get(s.slot.date) ?? new Set<string>();
        dayCategories.set(s.slot.date, used);
        if (!s.video) {
          const isUsed = (code: string) => [...used].some((name) => videoName('', name) === videoName('', code));
          s.slot.categories = [...s.slot.categories.filter((c) => !isUsed(c)), ...s.slot.categories.filter(isUsed)];
        }
        if (s.video && s.video.Status === 'Published') {
          s.notes.push('already published; left alone');
          s.error = 'already published';
          continue;
        }
        if (!s.video) await planSlot(sql, pool, s);
        if (s.video) used.add(s.video.Category);
        if (s.video) console.log(`  ${s.slot.slotKey}: ${s.video.OutputName} (${s.video.Category}, ${s.video.Status})`);
        else console.log(`  ${s.slot.slotKey}: NOT PLANNED - ${s.error}`);
      }

      const planned = todo.filter((s) => s.video?.Status === 'Planned');
      if (checker && planned.length) {
        console.log(`Fact-checking ${planned.length} video(s) (${mode})...`);
        const fc = await factCheckVideos(sql, pool, checker, planned.map((s) => s.video!.VideoId), (l) => console.log(`  ${l}`));
        factCheckLog.push({ round, checkedAt: new Date().toISOString(), ...fc });
        for (const s of planned) {
          if (fc.cancelledVideoIds.includes(s.video!.VideoId)) {
            s.notes.push(`${s.video!.OutputName} dropped by the fact check`);
            s.video = undefined;
            s.attempts++;
          }
        }
      }

      for (const s of todo.filter((x) => x.video && !x.error)) {
        const v = s.video!;
        try {
          const res = await pool
            .request()
            .input('VideoId', sql.Int, v.VideoId)
            .execute<{ OutputName: string; ThemeCode: string; QuizJson: string }>('video.usp_GetVideoJson');
          const row = res.recordset[0];
          s.quiz = validateQuiz(JSON.parse(row.QuizJson), row.OutputName);
          s.themeCode = row.ThemeCode;
          s.quizFile = path.join(workDir, 'quizzes', `${row.OutputName}.json`);
          fs.writeFileSync(s.quizFile, `${JSON.stringify(s.quiz, null, 2)}\n`);
        } catch (err) {
          const msg = (err as Error).message;
          if (v.Status === 'Planned' && round === 1) {
            await cancelVideo(sql, pool, v.OutputName, `export refused: ${msg}`);
            s.notes.push(`${v.OutputName} cancelled (export refused: ${msg})`);
            s.video = undefined;
            s.attempts++;
          } else {
            s.error = `export failed: ${msg}`;
          }
        }
      }
    }
    fs.writeFileSync(path.join(workDir, 'factcheck-report.json'), `${JSON.stringify({ mode, rounds: factCheckLog }, null, 2)}\n`);

    const ready = states.filter((s) => s.quiz);
    for (const s of states.filter((x) => !x.quiz && x.error !== 'already published')) {
      s.error ??= 'no video';
      console.error(`  ${s.slot.slotKey}: ${s.error}`);
    }

    /* Manifest in posting order, so the music rotation never gives neighbouring posts the same track. */
    const themeFor = (code: string) => {
      const f = path.join(THEMES_DIR, `${code}.json`);
      return fs.existsSync(f) ? posix(workDir, f) : code;
    };
    const jobs: RenderJob[] = ready.map((s) => ({
      outputName: s.video!.OutputName,
      quiz: posix(workDir, s.quizFile!),
      theme: themeFor(s.themeCode!),
      ...(s.slot.formatConfig.configOverrides ? { configOverrides: s.slot.formatConfig.configOverrides } : {}),
    }));
    const manifestPath = path.join(workDir, 'manifest.json');
    fs.writeFileSync(
      manifestPath,
      `${JSON.stringify({ name: batchName, outputDir: posix(workDir, renderDir), config: posix(workDir, videoConfigPath), jobs }, null, 2)}\n`,
    );
    console.log(`\n${ready.length} of ${states.length} video(s) ready. Manifest: ${rel(manifestPath)}`);

    if (values['plan-only'] || !ready.length) {
      if (values['plan-only']) console.log(`Render later with: npm run produce -- --start ${start} --days ${days}${formats ? ` --formats ${formats.join(',')}` : ''}`);
      process.exitCode = states.some((s) => s.error && s.error !== 'already published') ? 1 : 0;
      return;
    }

    /* 5. Render (resumes: finished videos are skipped). */
    console.log('\nRendering...');
    const tsxCli = require.resolve('tsx/cli');
    const args = [tsxCli, path.join(PROJECT_ROOT, 'scripts', 'batch-render.ts'), '--manifest', manifestPath];
    if (values.concurrency) args.push('--concurrency', values.concurrency);
    if (values.force) args.push('--force');
    const child = spawnSync(process.execPath, args, { stdio: 'inherit', cwd: PROJECT_ROOT });
    const rendererExit = child.status ?? 1;
    const reportPath = path.join(renderDir, 'batch-report.json');
    if (!fs.existsSync(reportPath)) throw new Error(`The renderer wrote no report (${rel(reportPath)})`);
    const report = JSON.parse(fs.readFileSync(reportPath, 'utf8')) as { jobs: ReportJob[] };
    const byName = new Map(report.jobs.map((j) => [j.name, j]));

    /* 6. Record render results. */
    for (const s of ready) {
      const job = byName.get(s.video!.OutputName);
      if (!job || job.status === 'pending') {
        s.error = `not rendered: the renderer stopped (exit code ${rendererExit}) before this video; see the output above`;
        continue;
      }
      const ok = job.status === 'rendered' || job.status === 'skipped';
      await pool
        .request()
        .input('OutputName', sql.VarChar(100), s.video!.OutputName)
        .input('StatusCode', sql.VarChar(20), ok ? 'Rendered' : 'Failed')
        .input('OutputPath', sql.NVarChar(1000), job.output ?? null)
        .input('DurationSeconds', sql.Decimal(7, 2), job.videoSeconds ?? null)
        .input('Notes', sql.NVarChar(1000), job.error ? job.error.slice(0, 1000) : null)
        .execute('video.usp_SetVideoStatus');
      if (!ok) s.error = `render failed: ${job.error ?? job.status}`;
    }

    /* 7. Package for publishing. */
    const rendered = ready.filter((s) => {
      const job = byName.get(s.video!.OutputName);
      return job && (job.status === 'rendered' || job.status === 'skipped') && job.output && fs.existsSync(path.resolve(PROJECT_ROOT, job.output));
    });
    console.log(`\nPackaging ${rendered.length} video(s) for publishing...`);
    const themes = loadThemes();
    const serveUrl = values['no-covers'] || !rendered.length ? null : await createBundle();
    const queue: Array<Record<string, string>> = [];
    fs.mkdirSync(publishDir, { recursive: true });

    for (const s of rendered) {
      const name = s.video!.OutputName;
      const job = byName.get(name)!;
      const dir = path.join(publishDir, name);
      fs.mkdirSync(dir, { recursive: true });
      const videoOut = path.join(dir, 'video.mp4');
      fs.rmSync(videoOut, { force: true });
      const source = path.resolve(PROJECT_ROOT, job.output!);
      try {
        fs.linkSync(source, videoOut);
      } catch {
        fs.copyFileSync(source, videoOut);
      }

      const resolved = resolveJob(jobs.find((j) => j.outputName === name)!, { themes, baseDir: workDir, defaultConfigPath: videoConfigPath });
      const { quiz, theme, config } = resolved.props;
      const timeline = buildTimeline(quiz, theme, config);

      if (serveUrl) {
        const composition = await selectComposition({ serveUrl, id: COMPOSITION_ID, inputProps: resolved.props, browserExecutable: browserExecutable() });
        const intro = timeline.scenes[0];
        await renderStill({
          composition,
          serveUrl,
          frame: intro.from + Math.round(intro.durationInFrames * 0.7),
          inputProps: resolved.props,
          output: path.join(dir, 'cover.jpg'),
          imageFormat: 'jpeg',
          jpegQuality: 90,
          browserExecutable: browserExecutable(),
          overwrite: true,
        });
      }

      const posts = buildPosts({ quiz, platforms: s.slot.formatConfig.platforms, captions: production.captions ?? {}, timeline, fps: config.video.fps });
      for (const p of posts) {
        fs.writeFileSync(path.join(dir, `${p.platform.toLowerCase()}.txt`), `${p.title ? `${p.title}\n\n` : ''}${p.caption}\n`);
      }
      const metadata = {
        video: name,
        format: s.slot.format,
        questions: quiz.questions.length,
        category: quiz.category,
        difficulty: quiz.difficulty,
        durationSeconds: job.videoSeconds,
        music: job.music,
        resolution: `${config.video.width}x${config.video.height}`,
        postAt: { local: `${s.slot.date} ${s.slot.time}`, timezone: production.timezone, utc: s.slot.postAtUtc },
        files: { video: 'video.mp4', ...(serveUrl ? { cover: 'cover.jpg' } : {}) },
        posts,
        answerKey: answerKey(quiz),
      };
      fs.writeFileSync(path.join(dir, 'metadata.json'), `${JSON.stringify(metadata, null, 2)}\n`);
      for (const p of posts) {
        queue.push({
          postAtLocal: `${s.slot.date} ${s.slot.time}`,
          postAtUtc: s.slot.postAtUtc,
          platform: PLATFORM_NAMES[p.platform] ?? p.platform,
          video: name,
          format: s.slot.format,
          category: quiz.category,
          seconds: String(job.videoSeconds ?? ''),
          file: posix(publishDir, videoOut),
          title: p.title ?? '',
          caption: p.caption,
        });
      }
      console.log(`  ${name}: ${posts.length} post(s)`);
    }

    queue.sort((a, b) => a.postAtUtc.localeCompare(b.postAtUtc) || a.platform.localeCompare(b.platform));
    const csvCell = (v: string) => (/[",\n\r]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v);
    const columns = ['postAtLocal', 'postAtUtc', 'platform', 'video', 'format', 'category', 'seconds', 'file', 'title', 'caption'];
    fs.writeFileSync(
      path.join(publishDir, 'publish-queue.csv'),
      `\uFEFF${[columns.join(','), ...queue.map((r) => columns.map((c) => csvCell(r[c] ?? '')).join(','))].join('\r\n')}\r\n`,
    );
    fs.writeFileSync(path.join(publishDir, 'publish-queue.json'), `${JSON.stringify(queue, null, 2)}\n`);

    const summary = states.map((s) => ({
      slot: s.slot.slotKey,
      postAt: `${s.slot.date} ${s.slot.time}`,
      video: s.video?.OutputName ?? null,
      category: s.quiz?.category ?? null,
      status: rendered.includes(s) ? 'ready-to-publish' : (s.error ?? 'not rendered'),
      notes: s.notes,
    }));
    fs.writeFileSync(path.join(publishDir, 'production-report.json'), `${JSON.stringify({ batch: batchName, start, days, slots: summary }, null, 2)}\n`);

    const failed = summary.filter((r) => r.status !== 'ready-to-publish' && r.status !== 'already published');
    console.log(`\n${rendered.length} video(s), ${queue.length} post(s) ready in ${rel(publishDir)}/`);
    console.log(`Posting order: ${rel(path.join(publishDir, 'publish-queue.csv'))}`);
    if (failed.length) {
      console.log(`${failed.length} slot(s) need attention:`);
      for (const f of failed) console.log(`  ${f.slot}: ${f.status}`);
    }
    process.exitCode = failed.length ? 1 : 0;
  } finally {
    await pool.close();
  }
};

main().catch((err) => {
  console.error(`Produce failed: ${(err as Error).message}`);
  process.exit(1);
});
