/**
 * Node-side content loading for the CLI scripts.
 *
 * Reads themes, quiz data and config from disk at run time (not at bundle
 * time), validates them and resolves render jobs into fully self-contained
 * composition props. This is the seam future automation plugs into: anything
 * that writes a job JSON file (e.g. a SQL export) can render a video.
 */
import fs from 'node:fs';
import path from 'node:path';
import type { DeepPartial, QuizCompositionProps, QuizVideo, Theme, VideoConfig } from '../../src/types';
import { deepMerge } from '../../src/utils/merge';
import { resolveThemeForQuiz, slugifyThemeId } from '../../src/utils/themeResolver';
import { validateConfig, validateQuestionCount, validateQuiz, validateTheme } from '../../src/utils/validation';

export const PROJECT_ROOT = path.resolve(__dirname, '..', '..');
export const THEMES_DIR = path.join(PROJECT_ROOT, 'themes');
export const DATA_DIR = path.join(PROJECT_ROOT, 'data');
export const DEFAULT_CONFIG_PATH = path.join(PROJECT_ROOT, 'config', 'video.config.json');

/** Theme used when a quiz's category has no matching theme file. */
export const FALLBACK_THEME_ID = 'generalknowledge';

export const readJson = (file: string): unknown => {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (err) {
    throw new Error(`Could not read JSON file ${file}: ${(err as Error).message}`);
  }
};

const jsonFilesIn = (dir: string): string[] =>
  fs.existsSync(dir)
    ? fs
        .readdirSync(dir)
        .filter((f) => f.toLowerCase().endsWith('.json'))
        .sort()
        .map((f) => path.join(dir, f))
    : [];

const baseName = (file: string): string => path.basename(file).replace(/\.json$/i, '');

/** Loads and validates every theme in /themes, keyed by slugified file name. */
export const loadThemes = (dir = THEMES_DIR): Record<string, Theme> =>
  Object.fromEntries(
    jsonFilesIn(dir).map((file) => {
      const id = slugifyThemeId(baseName(file));
      const theme = validateTheme(readJson(file), path.relative(PROJECT_ROOT, file));
      return [id, { ...theme, id: theme.id ?? id }];
    }),
  );

export interface LoadedQuiz {
  id: string;
  file: string;
  quiz: QuizVideo;
}

/** Loads and validates one quiz file. */
export const loadQuizFile = (file: string): LoadedQuiz => {
  const quiz = validateQuiz(readJson(file), path.relative(PROJECT_ROOT, file));
  return { id: quiz.id ?? baseName(file), file, quiz };
};

/** Loads and validates every quiz in /data. */
export const loadQuizzes = (dir = DATA_DIR): LoadedQuiz[] => jsonFilesIn(dir).map(loadQuizFile);

/** Loads the global config, applying optional overrides, and validates the result. */
export const loadConfig = (file = DEFAULT_CONFIG_PATH, overrides?: DeepPartial<VideoConfig>): VideoConfig => {
  const base = readJson(file) as VideoConfig;
  return validateConfig(deepMerge(base, overrides), path.relative(PROJECT_ROOT, file));
};

/**
 * A render job: the contract for automation.
 * - quiz:   inline quiz JSON, or a path / id of a file in /data
 * - theme:  inline theme JSON, or a theme id; defaults to the quiz's theme/category
 * - configOverrides: deep-partial overrides of config/video.config.json
 */
export interface RenderJob {
  outputName?: string;
  quiz: QuizVideo | string;
  theme?: Theme | string;
  configOverrides?: DeepPartial<VideoConfig>;
}

export interface ResolvedJob {
  name: string;
  props: QuizCompositionProps;
}

/** Finds a quiz by id (data/<id>.json or quiz.id) or by file path. */
export const findQuiz = (ref: string): LoadedQuiz => {
  const asPath = path.resolve(process.cwd(), ref);
  if (fs.existsSync(asPath) && fs.statSync(asPath).isFile()) {
    return loadQuizFile(asPath);
  }
  const match = loadQuizzes().find((q) => q.id === ref || baseName(q.file) === ref);
  if (!match) {
    throw new Error(`Quiz "${ref}" not found as a file or as an id in ${path.relative(PROJECT_ROOT, DATA_DIR)}/`);
  }
  return match;
};

const safeName = (value: string): string =>
  value
    .toLowerCase()
    .replace(/[^a-z0-9-_]+/g, '-')
    .replace(/^-+|-+$/g, '') || 'quiz';

/** Turns a job into complete, validated composition props. */
export const resolveJob = (
  job: RenderJob,
  themes: Record<string, Theme>,
  configPath = DEFAULT_CONFIG_PATH,
): ResolvedJob => {
  const loaded: LoadedQuiz =
    typeof job.quiz === 'string'
      ? findQuiz(job.quiz)
      : { id: job.quiz.id ?? job.outputName ?? safeName(job.quiz.category), file: '(inline)', quiz: validateQuiz(job.quiz, 'job.quiz') };

  let theme: Theme;
  if (job.theme && typeof job.theme === 'object') {
    theme = validateTheme(job.theme, 'job.theme');
  } else {
    const quizForTheme = job.theme ? { ...loaded.quiz, theme: job.theme } : loaded.quiz;
    theme = resolveThemeForQuiz(quizForTheme, themes, FALLBACK_THEME_ID);
  }

  const config = loadConfig(configPath, job.configOverrides);
  return {
    name: safeName(job.outputName ?? loaded.id),
    props: { quiz: validateQuestionCount(loaded.quiz, config, loaded.file), theme, config },
  };
};

/** Reads a job file containing a single job or an array of jobs. */
export const loadJobFile = (file: string): RenderJob[] => {
  const raw = readJson(path.resolve(process.cwd(), file));
  const jobs = Array.isArray(raw) ? raw : [raw];
  jobs.forEach((job, i) => {
    if (typeof job !== 'object' || job === null || !('quiz' in job)) {
      throw new Error(`${file}: job #${i + 1} must be an object with a "quiz" field`);
    }
  });
  return jobs as RenderJob[];
};
