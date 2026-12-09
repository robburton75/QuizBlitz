/**
 * Batch renderer.
 *
 *   npm run render                                  render every quiz in /data
 *   npm run render -- --quiz geography-quiz         render one quiz (id or file path)
 *   npm run render -- --quiz science-quiz --theme history   force a theme
 *   npm run render -- --job jobs/example-jobs.json  render jobs from a job file (automation)
 *   npm run render:stills                           render PNG stills of every scene instead
 *
 * Options:
 *   --out <dir>          output directory (default: out)
 *   --config <file>      alternative global config file
 *   --concurrency <n>    parallel browser tabs (default: Remotion's choice)
 *   --stills             render one PNG per scene instead of an MP4
 *
 * Environment:
 *   REMOTION_BROWSER_EXECUTABLE  path to a local Chrome / Chromium to use
 *                                (otherwise Remotion downloads Chrome Headless Shell once)
 */
import { bundle } from '@remotion/bundler';
import { renderMedia, renderStill, selectComposition } from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import { buildTimeline } from '../src/utils/timeline';
import {
  DEFAULT_CONFIG_PATH,
  PROJECT_ROOT,
  loadJobFile,
  loadQuizzes,
  loadThemes,
  resolveJob,
  type RenderJob,
  type ResolvedJob,
} from './lib/content';

const COMPOSITION_ID = 'QuizVideo';

interface CliOptions {
  quiz?: string;
  theme?: string;
  job?: string;
  out: string;
  config: string;
  concurrency?: number;
  stills: boolean;
}

const parseArgs = (argv: string[]): CliOptions => {
  const options: CliOptions = { out: 'out', config: DEFAULT_CONFIG_PATH, stills: false };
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
      case '--out':
        options.out = next();
        break;
      case '--config':
        options.config = path.resolve(process.cwd(), next());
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

const collectJobs = (options: CliOptions): RenderJob[] => {
  if (options.job) {
    return loadJobFile(options.job);
  }
  if (options.quiz) {
    return [{ quiz: options.quiz, theme: options.theme }];
  }
  return loadQuizzes().map((q) => ({ quiz: q.file, theme: options.theme, outputName: q.id }));
};

const formatSeconds = (frames: number, fps: number) => `${(frames / fps).toFixed(1)}s`;

const main = async () => {
  const options = parseArgs(process.argv.slice(2));
  const themes = loadThemes();
  const jobs: ResolvedJob[] = collectJobs(options).map((job) => resolveJob(job, themes, options.config));
  const outDir = path.resolve(process.cwd(), options.out);
  fs.mkdirSync(outDir, { recursive: true });

  console.log(`Bundling project...`);
  const serveUrl = await bundle({
    entryPoint: path.join(PROJECT_ROOT, 'src', 'index.ts'),
    rootDir: PROJECT_ROOT,
    publicDir: path.join(PROJECT_ROOT, 'public'),
  });

  const browserExecutable = process.env.REMOTION_BROWSER_EXECUTABLE ?? null;

  for (const [n, job] of jobs.entries()) {
    const { props } = job;
    const label = `[${n + 1}/${jobs.length}] ${job.name} (theme: ${props.theme.name})`;
    const composition = await selectComposition({
      serveUrl,
      id: COMPOSITION_ID,
      inputProps: props,
      browserExecutable,
    });

    if (options.stills) {
      const timeline = buildTimeline(props.quiz, props.theme, props.config);
      const dir = path.join(outDir, job.name);
      fs.mkdirSync(dir, { recursive: true });
      console.log(`${label}: rendering ${timeline.scenes.length} stills -> ${path.relative(process.cwd(), dir)}/`);
      for (const [i, scene] of timeline.scenes.entries()) {
        // Pick a moment where every element of the scene has entered.
        const offset =
          scene.kind === 'question'
            ? (scene.timerStartFrame ?? 0) + Math.round((scene.timerDurationInFrames ?? 0) * 0.5)
            : Math.round(scene.durationInFrames * 0.7);
        const frame = scene.from + offset;
        const name = `${String(i + 1).padStart(2, '0')}-${scene.kind}${scene.questionIndex !== undefined ? scene.questionIndex + 1 : ''}.png`;
        await renderStill({
          composition,
          serveUrl,
          frame,
          inputProps: props,
          output: path.join(dir, name),
          browserExecutable,
          overwrite: true,
        });
      }
      continue;
    }

    const output = path.join(outDir, `${job.name}.mp4`);
    console.log(`${label}: ${formatSeconds(composition.durationInFrames, composition.fps)} -> ${path.relative(process.cwd(), output)}`);
    let lastPct = -1;
    await renderMedia({
      composition,
      serveUrl,
      codec: 'h264',
      pixelFormat: 'yuv420p',
      imageFormat: 'jpeg',
      jpegQuality: 92,
      outputLocation: output,
      inputProps: props,
      browserExecutable,
      concurrency: options.concurrency ?? null,
      overwrite: true,
      onProgress: ({ progress }) => {
        const pct = Math.floor(progress * 100);
        if (pct % 10 === 0 && pct !== lastPct) {
          lastPct = pct;
          process.stdout.write(`  ${pct}%\n`);
        }
      },
    });
  }

  console.log(`Done. Output in ${path.relative(process.cwd(), outDir) || '.'}/`);
};

main().catch((err: unknown) => {
  console.error(err instanceof Error ? err.message : err);
  process.exit(1);
});
