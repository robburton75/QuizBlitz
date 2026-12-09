/**
 * Rendering engine shared by `npm run render` and `npm run batch`.
 * Bundles the Remotion project once, then renders any number of resolved jobs.
 */
import { bundle } from '@remotion/bundler';
import { renderMedia, renderStill, selectComposition } from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import { buildTimeline } from '../../src/utils/timeline';
import { PROJECT_ROOT, type ResolvedJob } from './content';

export const COMPOSITION_ID = 'QuizVideo';

/** Local Chrome / Chromium to use instead of Remotion's downloaded Headless Shell. */
export const browserExecutable = (): string | null => process.env.REMOTION_BROWSER_EXECUTABLE ?? null;

/** Bundles the project (webpack) once; the returned URL is reused for every render. */
export const createBundle = (): Promise<string> =>
  bundle({
    entryPoint: path.join(PROJECT_ROOT, 'src', 'index.ts'),
    rootDir: PROJECT_ROOT,
    publicDir: path.join(PROJECT_ROOT, 'public'),
  });

export interface VideoRenderOptions {
  serveUrl: string;
  outDir: string;
  concurrency?: number | null;
  /** Called with 0-1 progress. */
  onProgress?: (progress: number) => void;
}

/** Renders one job to `<outDir>/<job.name>.mp4` and returns the file path. */
export const renderVideo = async (job: ResolvedJob, options: VideoRenderOptions): Promise<string> => {
  const { serveUrl, outDir, concurrency = null, onProgress } = options;
  fs.mkdirSync(outDir, { recursive: true });
  const composition = await selectComposition({
    serveUrl,
    id: COMPOSITION_ID,
    inputProps: job.props,
    browserExecutable: browserExecutable(),
  });
  const output = path.join(outDir, `${job.name}.mp4`);
  // Render to a temporary name and rename at the end, so an interrupted
  // render never leaves a truncated file that looks finished.
  const partial = path.join(outDir, `${job.name}.partial.mp4`);
  await renderMedia({
    composition,
    serveUrl,
    codec: 'h264',
    pixelFormat: 'yuv420p',
    imageFormat: 'jpeg',
    jpegQuality: 92,
    outputLocation: partial,
    inputProps: job.props,
    browserExecutable: browserExecutable(),
    concurrency,
    overwrite: true,
    onProgress: ({ progress }) => onProgress?.(progress),
  });
  fs.renameSync(partial, output);
  return output;
};

/** Renders one PNG per scene to `<outDir>/<job.name>/` and returns the file paths. */
export const renderSceneStills = async (job: ResolvedJob, options: Omit<VideoRenderOptions, 'onProgress'>): Promise<string[]> => {
  const { serveUrl, outDir } = options;
  const composition = await selectComposition({
    serveUrl,
    id: COMPOSITION_ID,
    inputProps: job.props,
    browserExecutable: browserExecutable(),
  });
  const timeline = buildTimeline(job.props.quiz, job.props.theme, job.props.config);
  const dir = path.join(outDir, job.name);
  fs.mkdirSync(dir, { recursive: true });
  const files: string[] = [];
  for (const [i, scene] of timeline.scenes.entries()) {
    // Pick a moment where every element of the scene has entered.
    const offset =
      scene.kind === 'question'
        ? (scene.timerStartFrame ?? 0) + Math.round((scene.timerDurationInFrames ?? 0) * 0.5)
        : Math.round(scene.durationInFrames * 0.7);
    const name = `${String(i + 1).padStart(2, '0')}-${scene.kind}${scene.questionIndex !== undefined ? scene.questionIndex + 1 : ''}.png`;
    const output = path.join(dir, name);
    await renderStill({
      composition,
      serveUrl,
      frame: scene.from + offset,
      inputProps: job.props,
      output,
      browserExecutable: browserExecutable(),
      overwrite: true,
    });
    files.push(output);
  }
  return files;
};

/** Duration of a resolved job in seconds. */
export const jobDurationSeconds = (job: ResolvedJob): number => {
  const timeline = buildTimeline(job.props.quiz, job.props.theme, job.props.config);
  return timeline.durationInFrames / job.props.config.video.fps;
};
