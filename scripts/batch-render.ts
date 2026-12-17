/**
 * Batch renderer: render tens or hundreds of quiz videos unattended.
 *
 *   npm run batch -- --manifest batch/sample-100/manifest.json
 *   npm run batch -- --quiz-dir path/to/quizzes/            every *.json quiz in a folder
 *   npm run batch -- --quiz-dir path/to/quizzes/ --theme path/to/theme.json
 *
 * Useful options:
 *   --limit <n>          render at most n jobs (e.g. a quick test of the first 3)
 *   --start <n>          start at job n (1-based)
 *   --only <a,b,c>       render only these output names
 *   --dry-run            validate every job and print the plan without rendering
 *   --force              re-render videos that already exist (default: skip them, so
 *                        an interrupted batch resumes where it stopped)
 *   --stop-on-error      stop at the first failure (default: log it and carry on)
 *   --out <dir>          output folder (default: the manifest's outputDir, or out/batch)
 *   --config <file>      config JSON for jobs that don't name one
 *   --themes-dir <dir>   folder of theme JSON files used for theme ids (default: themes/)
 *   --concurrency <n>    parallel browser tabs per video
 *
 * Manifest format (all paths are relative to the manifest file):
 *   {
 *     "name": "december-week-2",
 *     "outputDir": "../../out/december-week-2",
 *     "config": "../../config/video.config.json",            // optional
 *     "defaults": { "configOverrides": { ... } },             // optional, merged into every job
 *     "jobs": [
 *       { "outputName": "quiz-001", "quiz": "quizzes/quiz-001.json", "theme": "../../themes/geography.json" },
 *       { "outputName": "quiz-002", "quiz": { ...inline quiz... }, "music": "neon-drive" }   // pin a track
 *     ]
 *   }
 * A plain array of jobs is accepted too.
 *
 * A JSON report (batch-report.json) is written to the output folder after every
 * job, and the process exits with code 1 if any job failed.
 */
import fs from 'node:fs';
import path from 'node:path';
import type { DeepPartial, VideoConfig } from '../src/types';
import { deepMerge } from '../src/utils/merge';
import { hashString } from '../src/utils/music';
import {
  DEFAULT_CONFIG_PATH,
  PROJECT_ROOT,
  THEMES_DIR,
  loadThemes,
  readJson,
  resolveFile,
  resolveJob,
  safeName,
  type RenderJob,
  type ResolvedJob,
} from './lib/content';
import { createBundle, jobDurationSeconds, renderVideo } from './lib/renderer';

interface Manifest {
  name?: string;
  outputDir?: string;
  config?: string;
  defaults?: Omit<RenderJob, 'quiz' | 'outputName'>;
  jobs: RenderJob[];
}

interface CliOptions {
  manifest?: string;
  quizDir?: string;
  theme?: string;
  out?: string;
  config?: string;
  themesDir: string;
  limit?: number;
  start: number;
  only?: string[];
  dryRun: boolean;
  force: boolean;
  stopOnError: boolean;
  concurrency?: number;
}

type JobStatus = 'rendered' | 'skipped' | 'failed' | 'invalid' | 'pending';

interface ReportEntry {
  index: number;
  name: string;
  source: string;
  theme?: string;
  /** Background-music track. */
  music?: string;
  questions?: number;
  videoSeconds?: number;
  status: JobStatus;
  output?: string;
  renderSeconds?: number;
  error?: string;
}

const parseArgs = (argv: string[]): CliOptions => {
  const o: CliOptions = { themesDir: THEMES_DIR, start: 1, dryRun: false, force: false, stopOnError: false };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    const next = () => {
      const value = argv[++i];
      if (value === undefined) throw new Error(`Missing value for ${arg}`);
      return value;
    };
    const positiveInt = (value: string) => {
      const n = Number(value);
      if (!Number.isInteger(n) || n < 1) throw new Error(`${arg} must be a whole number >= 1`);
      return n;
    };
    switch (arg) {
      case '--manifest':
        o.manifest = next();
        break;
      case '--quiz-dir':
        o.quizDir = next();
        break;
      case '--theme':
        o.theme = next();
        break;
      case '--out':
        o.out = next();
        break;
      case '--config':
        o.config = next();
        break;
      case '--themes-dir':
        o.themesDir = path.resolve(process.cwd(), next());
        break;
      case '--limit':
        o.limit = positiveInt(next());
        break;
      case '--start':
        o.start = positiveInt(next());
        break;
      case '--only':
        o.only = next()
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean);
        break;
      case '--dry-run':
        o.dryRun = true;
        break;
      case '--force':
        o.force = true;
        break;
      case '--stop-on-error':
        o.stopOnError = true;
        break;
      case '--concurrency':
        o.concurrency = positiveInt(next());
        break;
      case '--help':
      case '-h':
        console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]);
        process.exit(0);
        break;
      default:
        throw new Error(`Unknown argument: ${arg}`);
    }
  }
  if (!o.manifest && !o.quizDir) {
    throw new Error('Pass --manifest <file> or --quiz-dir <folder>. Run with --help for details.');
  }
  return o;
};

/** Loads the jobs, the folder their relative paths resolve against, and batch settings. */
const loadBatch = (o: CliOptions): { name: string; baseDir: string; outDir: string; configPath: string; jobs: RenderJob[] } => {
  const configFromCli = o.config ? resolveFile(o.config) : null;
  if (o.config && !configFromCli) throw new Error(`Config file not found: ${o.config}`);

  if (o.quizDir) {
    const dir = path.resolve(process.cwd(), o.quizDir);
    if (!fs.existsSync(dir)) throw new Error(`Quiz folder not found: ${o.quizDir}`);
    const files = fs
      .readdirSync(dir)
      .filter((f) => f.toLowerCase().endsWith('.json'))
      .sort();
    return {
      name: path.basename(dir),
      baseDir: dir,
      outDir: path.resolve(process.cwd(), o.out ?? path.join('out', 'batch', safeName(path.basename(dir)))),
      configPath: configFromCli ?? DEFAULT_CONFIG_PATH,
      jobs: files.map((f) => ({ quiz: f, theme: o.theme, outputName: f.replace(/\.json$/i, '') })),
    };
  }

  const manifestPath = path.resolve(process.cwd(), o.manifest as string);
  const baseDir = path.dirname(manifestPath);
  const raw = readJson(manifestPath);
  const manifest: Manifest = Array.isArray(raw) ? { jobs: raw as RenderJob[] } : (raw as Manifest);
  if (!Array.isArray(manifest.jobs)) throw new Error(`${o.manifest}: "jobs" must be an array`);

  let configPath = configFromCli ?? DEFAULT_CONFIG_PATH;
  if (!configFromCli && manifest.config) {
    const file = resolveFile(manifest.config, baseDir);
    if (!file) throw new Error(`${o.manifest}: config file not found: ${manifest.config}`);
    configPath = file;
  }
  const name = manifest.name ?? path.basename(baseDir);
  const outDir = o.out
    ? path.resolve(process.cwd(), o.out)
    : manifest.outputDir
      ? path.resolve(baseDir, manifest.outputDir)
      : path.join(PROJECT_ROOT, 'out', 'batch', safeName(name));

  const defaults = manifest.defaults ?? {};
  const jobs = manifest.jobs.map((job) => ({
    ...defaults,
    ...job,
    theme: job.theme ?? o.theme ?? defaults.theme,
    configOverrides: deepMerge(
      (defaults.configOverrides ?? {}) as DeepPartial<VideoConfig>,
      job.configOverrides ?? {},
    ) as DeepPartial<VideoConfig>,
  }));
  return { name, baseDir, outDir, configPath, jobs };
};

const formatDuration = (seconds: number): string => {
  const s = Math.round(seconds);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  return h ? `${h}h ${m}m` : m ? `${m}m ${s % 60}s` : `${s}s`;
};

const main = async () => {
  const o = parseArgs(process.argv.slice(2));
  const themes = loadThemes(o.themesDir);
  const batch = loadBatch(o);

  // ---- Select and validate jobs (no rendering yet) --------------------------
  let selected = batch.jobs.map((job, i) => ({ job, index: i + 1 })).filter(({ index }) => index >= o.start);
  if (o.only) {
    const wanted = new Set(o.only);
    selected = selected.filter(({ job, index }) => wanted.has(job.outputName ?? String(index)));
  }
  if (o.limit) selected = selected.slice(0, o.limit);

  // Music takes turns through the library in manifest order (see src/utils/music.ts), so
  // consecutive videos, e.g. one day's posts, never share a track. The rotation's starting point
  // depends on the batch name, so each week's batch doesn't open the same way. Based on the
  // manifest position, so --start / --only / resumed runs keep each video's track.
  const rotationStart = hashString(batch.name);
  const report: ReportEntry[] = [];
  const valid: Array<{ entry: ReportEntry; job: ResolvedJob }> = [];
  for (const { job, index } of selected) {
    const fallbackName = job.outputName ?? (typeof job.quiz === 'string' ? job.quiz : `job-${index}`);
    try {
      const resolved = resolveJob(job, {
        themes,
        baseDir: batch.baseDir,
        defaultConfigPath: batch.configPath,
        rotationIndex: rotationStart + index - 1,
      });
      const entry: ReportEntry = {
        index,
        name: resolved.name,
        source: resolved.source,
        theme: resolved.props.theme.name,
        music: resolved.music,
        questions: resolved.props.quiz.questions.length,
        videoSeconds: Number(jobDurationSeconds(resolved).toFixed(1)),
        status: 'pending',
      };
      report.push(entry);
      valid.push({ entry, job: resolved });
    } catch (err) {
      report.push({ index, name: safeName(fallbackName), source: String(fallbackName), status: 'invalid', error: (err as Error).message });
    }
  }

  const invalid = report.filter((r) => r.status === 'invalid');
  const totalVideo = valid.reduce((sum, v) => sum + (v.entry.videoSeconds ?? 0), 0);
  console.log(`Batch "${batch.name}": ${selected.length} job(s) selected of ${batch.jobs.length}`);
  console.log(`  valid: ${valid.length}, invalid: ${invalid.length}, total video: ${formatDuration(totalVideo)}`);
  console.log(`  output: ${path.relative(process.cwd(), batch.outDir) || '.'}/`);
  invalid.forEach((r) => console.log(`  INVALID #${r.index} ${r.name}: ${r.error?.replace(/\n/g, '\n    ')}`));

  if (o.dryRun) {
    valid.forEach(({ entry }) =>
      console.log(`  #${entry.index} ${entry.name}  ${entry.theme}, ${entry.questions} questions, ${entry.videoSeconds}s, music: ${entry.music ?? 'off'}`),
    );
    process.exit(invalid.length ? 1 : 0);
  }
  if (invalid.length && o.stopOnError) {
    throw new Error(`${invalid.length} invalid job(s); fix them or drop --stop-on-error to render the rest.`);
  }

  // ---- Render ---------------------------------------------------------------
  fs.mkdirSync(batch.outDir, { recursive: true });
  const reportPath = path.join(batch.outDir, 'batch-report.json');
  const writeReport = () =>
    fs.writeFileSync(
      reportPath,
      JSON.stringify({ batch: batch.name, updatedAt: new Date().toISOString(), jobs: report }, null, 2),
    );
  writeReport();

  console.log('Bundling project...');
  const serveUrl = await createBundle();
  const started = Date.now();
  let renderedCount = 0;
  let renderTime = 0;

  for (const [n, { entry, job }] of valid.entries()) {
    const output = path.join(batch.outDir, `${job.name}.mp4`);
    const label = `[${n + 1}/${valid.length}] ${job.name} (${entry.theme}, ${entry.questions}q, ${entry.videoSeconds}s)`;
    if (!o.force && fs.existsSync(output)) {
      entry.status = 'skipped';
      entry.output = path.relative(process.cwd(), output);
      console.log(`${label}: already rendered, skipping (use --force to redo)`);
      writeReport();
      continue;
    }
    const jobStart = Date.now();
    try {
      let lastStep = -1;
      console.log(label);
      process.stdout.write('  ');
      await renderVideo(job, {
        serveUrl,
        outDir: batch.outDir,
        concurrency: o.concurrency ?? null,
        onProgress: (p) => {
          const step = Math.floor(p * 4);
          if (step !== lastStep) {
            lastStep = step;
            process.stdout.write(`${step * 25}% `);
          }
        },
      });
      const seconds = (Date.now() - jobStart) / 1000;
      renderedCount++;
      renderTime += seconds;
      entry.status = 'rendered';
      entry.output = path.relative(process.cwd(), output);
      entry.renderSeconds = Number(seconds.toFixed(1));
      const remaining = valid.length - n - 1;
      const eta = remaining ? `, about ${formatDuration((renderTime / renderedCount) * remaining)} left` : '';
      process.stdout.write(`done in ${formatDuration(seconds)}${eta}\n`);
    } catch (err) {
      entry.status = 'failed';
      entry.error = (err as Error).message;
      entry.renderSeconds = Number(((Date.now() - jobStart) / 1000).toFixed(1));
      process.stdout.write(`FAILED\n  ${entry.error}\n`);
      if (o.stopOnError) {
        writeReport();
        throw new Error(`Stopped after failure in ${job.name}.`);
      }
    }
    writeReport();
  }

  const count = (s: JobStatus) => report.filter((r) => r.status === s).length;
  console.log(
    `\nFinished in ${formatDuration((Date.now() - started) / 1000)}: ` +
      `${count('rendered')} rendered, ${count('skipped')} skipped, ${count('failed')} failed, ${count('invalid')} invalid.`,
  );
  console.log(`Report: ${path.relative(process.cwd(), reportPath)}`);
  if (count('failed') || count('invalid')) process.exit(1);
};

main().catch((err: unknown) => {
  console.error(err instanceof Error ? err.message : err);
  process.exit(1);
});
