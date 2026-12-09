/**
 * Studio content registry.
 *
 * Discovers every JSON file in /themes and /data at bundle time using
 * webpack's `require.context`, so adding a theme or quiz file makes it appear
 * in the Studio automatically, with no code change.
 */
import type { QuizVideo, Theme } from './types';
import { slugifyThemeId } from './utils/themeResolver';
import { validateQuiz, validateTheme } from './utils/validation';

const fileId = (path: string): string => path.replace(/^.*\//, '').replace(/\.json$/i, '');

const themeFiles = require.context('../themes', false, /\.json$/);
const dataFiles = require.context('../data', false, /\.json$/);

/** All themes keyed by id (file name slug). */
export const themes: Record<string, Theme> = Object.fromEntries(
  themeFiles.keys().map((key) => {
    const id = slugifyThemeId(fileId(key));
    const theme = validateTheme(themeFiles(key), `themes/${fileId(key)}.json`);
    return [id, { ...theme, id: theme.id ?? id }];
  }),
);

/** All sample quizzes keyed by id (`quiz.id` or file name). */
export const quizzes: Array<{ id: string; quiz: QuizVideo }> = dataFiles.keys().map((key) => {
  const quiz = validateQuiz(dataFiles(key), `data/${fileId(key)}.json`);
  return { id: quiz.id ?? fileId(key), quiz };
});
