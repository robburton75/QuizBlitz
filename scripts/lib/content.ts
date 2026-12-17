/**
 * Node-side content loading for the CLI scripts.
 *
 * Reads quiz data, themes and config from disk at run time (never at bundle
 * time), validates them and resolves render jobs into fully self-contained
 * composition props. This is the seam automation plugs into: anything that
 * can write JSON files (a SQL export, an API, a spreadsheet macro) can render
 * videos without touching the code.
 *
 * Every quiz, theme and config reference can be either:
 *  - a JSON file path (absolute, or relative to the job/manifest file or the
 *    current working directory), or
 *  - inline JSON (quiz / theme objects inside a job), or
 *  - an id: a quiz in /data or a theme in /themes (or --themes-dir).
 */
import fs from 'node:fs';
import path from 'node:path';
import type { DeepPartial, QuizCompositionProps, QuizVideo, Theme, VideoConfig } from '../../src/types';
import { deepMerge } from '../../src/utils/merge';
import { selectMusic } from '../../src/utils/music';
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

const isFile = (p: string): boolean => fs.existsSync(p) && fs.statSync(p).isFile();

/** True when a reference string looks like a file path rather than an id. */
export const looksLikePath = (ref: string): boolean => /[\\/]/.test(ref) || /\.json$/i.test(ref);

/**
 * Resolves a file reference. Relative paths are tried against `baseDir`
 * (e.g. the folder of the job file) first, then the current working directory.
 * Returns null when no file exists.
 */
export const resolveFile = (ref: string, baseDir?: string): string | null => {
  if (path.isAbsolute(ref)) {
    return isFile(ref) ? ref : null;
  }
  const candidates = [baseDir ? path.resolve(baseDir, ref) : null, path.resolve(process.cwd(), ref)];
  return candidates.find((c): c is string => c !== null && isFile(c)) ?? null;
};

const relative = (file: string): string => path.relative(process.cwd(), file) || file;

/** Loads and validates a single theme file. Its id defaults to the file name. */
export const loadThemeFile = (file: string): Theme => {
  const theme = validateTheme(readJson(file), relative(file));
  return { ...theme, id: theme.id ?? slugifyThemeId(baseName(file)) };
};

/** Loads and validates every theme in a folder, keyed by slugified file name. */
export const loadThemes = (dir = THEMES_DIR): Record<string, Theme> =>
  Object.fromEntries(jsonFilesIn(dir).map((file) => [slugifyThemeId(baseName(file)), loadThemeFile(file)]));

export interface LoadedQuiz {
  id: string;
  file: string;
  quiz: QuizVideo;
}

/** Loads and validates one quiz file. */
export const loadQuizFile = (file: string): LoadedQuiz => {
  const quiz = validateQuiz(readJson(file), relative(file));
  return { id: quiz.id ?? baseName(file), file, quiz };
};

/** Loads and validates every quiz in a folder (default /data). */
export const loadQuizzes = (dir = DATA_DIR): LoadedQuiz[] => jsonFilesIn(dir).map(loadQuizFile);

/** Loads the global config, applying optional overrides, and validates the result. */
export const loadConfig = (file = DEFAULT_CONFIG_PATH, overrides?: DeepPartial<VideoConfig>): VideoConfig => {
  const base = readJson(file) as VideoConfig;
  return validateConfig(deepMerge(base, overrides), relative(file));
};

/**
 * A render job: the contract for automation.
 * - quiz:   inline quiz JSON, a quiz JSON file path, or an id in /data
 * - theme:  inline theme JSON, a theme JSON file path, or a theme id;
 *           omitted = picked from the quiz's `theme` / `category`
 * - config: optional config JSON file path (default config/video.config.json)
 * - configOverrides: deep-partial overrides applied on top of the config
 * - music:  optional track id from config.audio.musicLibrary, or an audio
 *           file (relative to /public, or a URL); omitted = the rotation picks
 */
export interface RenderJob {
  outputName?: string;
  quiz: QuizVideo | string;
  theme?: Theme | string;
  config?: string;
  configOverrides?: DeepPartial<VideoConfig>;
  music?: string;
}

export interface ResolvedJob {
  name: string;
  props: QuizCompositionProps;
  /** Where the quiz came from (file path or "(inline)"), for logs and reports. */
  source: string;
  /** Background-music track id (or file name), or undefined when music is off. */
  music?: string;
}

export interface ResolveOptions {
  /** Available themes by id (for id references and category fallback). */
  themes: Record<string, Theme>;
  /** Folder that relative paths in the job are resolved against. */
  baseDir?: string;
  /** Config file used when the job doesn't name one. */
  defaultConfigPath?: string;
  /** Position in the music rotation (e.g. the job's index in a batch). Omitted = picked from the quiz id. */
  rotationIndex?: number;
}

/** Finds a quiz by file path or by id (data/<id>.json or quiz.id). */
export const findQuiz = (ref: string, baseDir?: string): LoadedQuiz => {
  const file = resolveFile(ref, baseDir);
  if (file) {
    return loadQuizFile(file);
  }
  if (looksLikePath(ref)) {
    throw new Error(`Quiz file not found: ${ref}${baseDir ? ` (looked in ${relative(baseDir)} and the current folder)` : ''}`);
  }
  const match = loadQuizzes().find((q) => q.id === ref || baseName(q.file) === ref);
  if (!match) {
    throw new Error(`Quiz "${ref}" not found as a file or as an id in ${path.relative(PROJECT_ROOT, DATA_DIR)}/`);
  }
  return match;
};

/** Finds a theme by file path or by id. */
export const findTheme = (ref: string, themes: Record<string, Theme>, baseDir?: string): Theme => {
  const file = resolveFile(ref, baseDir);
  if (file) {
    return loadThemeFile(file);
  }
  if (looksLikePath(ref)) {
    throw new Error(`Theme file not found: ${ref}${baseDir ? ` (looked in ${relative(baseDir)} and the current folder)` : ''}`);
  }
  const theme = themes[slugifyThemeId(ref)];
  if (!theme) {
    throw new Error(`Theme "${ref}" not found. Available themes: ${Object.keys(themes).join(', ') || '(none)'}`);
  }
  return theme;
};

export const safeName = (value: string): string =>
  value
    .toLowerCase()
    .replace(/[^a-z0-9-_]+/g, '-')
    .replace(/^-+|-+$/g, '') || 'quiz';

/** Turns a job into complete, validated composition props. */
export const resolveJob = (job: RenderJob, options: ResolveOptions): ResolvedJob => {
  const { themes, baseDir, defaultConfigPath = DEFAULT_CONFIG_PATH, rotationIndex } = options;

  const loaded: LoadedQuiz =
    typeof job.quiz === 'string'
      ? findQuiz(job.quiz, baseDir)
      : {
          id: job.quiz.id ?? job.outputName ?? safeName(job.quiz.category),
          file: '(inline)',
          quiz: validateQuiz(job.quiz, 'job.quiz'),
        };

  let theme: Theme;
  if (job.theme && typeof job.theme === 'object') {
    theme = validateTheme(job.theme, 'job.theme');
  } else if (typeof job.theme === 'string') {
    theme = findTheme(job.theme, themes, baseDir);
  } else if (loaded.quiz.theme && looksLikePath(loaded.quiz.theme)) {
    // A quiz file may also point at its theme file directly. Relative to the quiz file.
    theme = findTheme(loaded.quiz.theme, themes, loaded.file === '(inline)' ? baseDir : path.dirname(loaded.file));
  } else {
    theme = resolveThemeForQuiz(loaded.quiz, themes, FALLBACK_THEME_ID);
  }

  let configPath = defaultConfigPath;
  if (job.config) {
    const file = resolveFile(job.config, baseDir);
    if (!file) throw new Error(`Config file not found: ${job.config}`);
    configPath = file;
  }
  const config = loadConfig(configPath, job.configOverrides);
  if (job.music !== undefined && (typeof job.music !== 'string' || !job.music.trim())) {
    throw new Error('job.music must be a track id or an audio file path');
  }
  const quiz = validateQuestionCount(loaded.quiz, config, relative(loaded.file));
  const music = selectMusic({ ...quiz, id: quiz.id ?? loaded.id }, theme, config, { track: job.music, rotationIndex });

  return {
    name: safeName(job.outputName ?? loaded.id),
    props: { quiz, theme, config, ...(music ? { music: music.file } : {}) },
    source: loaded.file === '(inline)' ? '(inline)' : relative(loaded.file),
    music: music?.id,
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
