/**
 * Render quiz videos from JSON.
 *
 *   npm run render                                         every quiz in /data
 *   npm run render -- --quiz path/to/quiz.json             one quiz from a JSON file
 *   npm run render -- --quiz path/to/quiz.json --theme path/to/theme.json
 *   npm run render -- --quiz geography-quiz --theme history          ids work too
 *   npm run render -- --quiz q.json --theme t.json --config c.json   custom config file
 *   npm run render -- --job jobs/example-jobs.json         jobs from a job file
 *   npm run render:stills -- --quiz path/to/quiz.json      one PNG per scene instead of an MP4
 *
 * For hundreds of videos with resume and a report, use `npm run batch` (scripts/batch-render.ts).
 *
 * Options:
 *   --quiz <file|id>       quiz JSON file path, or an id from /data
 *   --theme <file|id>      theme JSON file path, or a theme id (default: from the quiz)
 *   --config <file>        global config JSON file (default: config/video.config.json)
 *   --job <file>           job file (one job or an array; paths inside are relative to the file)
 *   --themes-dir <dir>     folder of theme JSON files used for theme ids (default: themes/)
 *   --name <name>          output file name (without .mp4) for a single --quiz render
 *   --out <dir>            output directory (default: out)
 *   --concurrency <n>      parallel browser tabs per video (default: Remotion's choice)
 *   --stills               render one PNG per scene instead of an MP4
 *
 * Environment:
 *   REMOTION_BROWSER_EXECUTABLE  path to a local Chrome / Chromium to use
 *                                (otherwise Remotion downloads Chrome Headless Shell once)
 */
import fs from 'node:fs';
import path from 'node:path';
import {
  DEFAULT_CONFIG_PATH,
  THEMES_DIR,
  loadJobFile,
  loadQuizzes,
  loadThemes,
  resolveFile,
  resolveJob,
  type RenderJob,
  type ResolvedJob,
} from './lib/content';
import { createBundle, jobDurationSeconds, renderSceneStills, renderVideo } from './lib/renderer';

interface CliOptions {
  quiz?: string;
  theme?: string;
  job?: string;
  name?: string;
  out: string;
  config: string;
  themesDir: string;
  concurrency?: number;
  stills: boolean;
}

const parseArgs = (argv: string[]): CliOptions => {
  const options: CliOptions = { out: 'out', config: DEFAULT_CONFIG_PATH, themesDir: THEMES_DIR, stills: false };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    const next = () => {
      const value = argv[++i];
      if (value === undefined) throw new Error(`Missing value for ${arg}`);
      return value;
    };
    switch (arg) {
      case '--quiz':
        options.quiz = next();
        break;
      case '--theme':
        options.theme = next();
        break;
      case '--job':
        options.job = next();
        break;
      case '--name':
        options.name = next();
        break;
      case '--out':
        options.out = next();
        break;
      case '--config': {
        const ref = next();
        const file = resolveFile(ref);
        if (!file) throw new Error(`Config file not found: ${ref}`);
        options.config = file;
        break;
      }
      case '--themes-dir':
        options.themesDir = path.resolve(process.cwd(), next());
        break;
      case '--concurrency':
        options.concurrency = Number(next());
        break;
      case '--stills':
        options.stills = true;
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
  return options;
};

const collectJobs = (options: CliOptions, themes: ReturnType<typeof loadThemes>): ResolvedJob[] => {
  const resolveOptions = { themes, defaultConfigPath: options.config };
  if (options.job) {
    const baseDir = path.dirname(path.resolve(process.cwd(), options.job));
    return loadJobFile(options.job).map((job, rotationIndex) => resolveJob(job, { ...resolveOptions, baseDir, rotationIndex }));
  }
  if (options.quiz) {
    return [resolveJob({ quiz: options.quiz, theme: options.theme, outputName: options.name }, resolveOptions)];
  }
  return loadQuizzes().map((q, rotationIndex) =>
    resolveJob({ quiz: q.file, theme: options.theme, outputName: q.id } satisfies RenderJob, { ...resolveOptions, rotationIndex }),
  );
};

const main = async () => {
  const options = parseArgs(process.argv.slice(2));
  const themes = loadThemes(options.themesDir);
  // Resolve and validate everything before spending time on bundling.
  const jobs = collectJobs(options, themes);
  const outDir = path.resolve(process.cwd(), options.out);

  console.log('Bundling project...');
  const serveUrl = await createBundle();

  for (const [n, job] of jobs.entries()) {
    const label = `[${n + 1}/${jobs.length}] ${job.name} (theme: ${job.props.theme.name}, ${job.props.quiz.questions.length} questions, music: ${job.music ?? 'off'})`;
    if (options.stills) {
      const files = await renderSceneStills(job, { serveUrl, outDir });
      console.log(`${label}: ${files.length} stills -> ${path.relative(process.cwd(), path.dirname(files[0]))}/`);
      continue;
    }
    console.log(`${label}: ${jobDurationSeconds(job).toFixed(1)}s`);
    let lastStep = -1;
    const output = await renderVideo(job, {
      serveUrl,
      outDir,
      concurrency: options.concurrency ?? null,
      onProgress: (p) => {
        const step = Math.floor(p * 10);
        if (step !== lastStep) {
          lastStep = step;
          process.stdout.write(`  ${step * 10}%\n`);
        }
      },
    });
    console.log(`  -> ${path.relative(process.cwd(), output)}`);
  }
  console.log(`Done. Output in ${path.relative(process.cwd(), outDir) || '.'}/`);
};

main().catch((err: unknown) => {
  console.error(err instanceof Error ? err.message : err);
  process.exit(1);
});
