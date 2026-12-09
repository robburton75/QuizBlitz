import type { LabelConfig, QuizVideo, Theme, VideoConfig } from '../types';

/**
 * Converts any category / theme name into a theme id:
 * "General Knowledge" -> "generalknowledge", "Sport" -> "sport".
 * Theme files are named with this slug, so a new category only needs a new
 * JSON file in /themes, never a code change.
 */
export const slugifyThemeId = (value: string): string => value.toLowerCase().replace(/[^a-z0-9]/g, '');

/** The theme id a quiz asks for: its explicit `theme`, otherwise its category. */
export const themeIdForQuiz = (quiz: Pick<QuizVideo, 'theme' | 'category'>): string =>
  slugifyThemeId(quiz.theme ?? quiz.category);

/**
 * Picks the theme for a quiz from a registry of available themes.
 * Falls back to `fallbackId` (if given) when no theme matches, and throws a
 * descriptive error otherwise so automation fails loudly instead of rendering
 * an unstyled video.
 */
export const resolveThemeForQuiz = (
  quiz: Pick<QuizVideo, 'theme' | 'category'>,
  themes: Record<string, Theme>,
  fallbackId?: string,
): Theme => {
  const wanted = themeIdForQuiz(quiz);
  const match = themes[wanted] ?? (fallbackId ? themes[slugifyThemeId(fallbackId)] : undefined);
  if (!match) {
    throw new Error(
      `No theme found for "${quiz.theme ?? quiz.category}" (looked for "${wanted}"). ` +
        `Available themes: ${Object.keys(themes).join(', ') || '(none)'}`,
    );
  }
  return match;
};

/** Merges global labels with per-quiz overrides. */
export const resolveLabels = (config: VideoConfig, quiz: QuizVideo): LabelConfig => ({
  ...config.labels,
  ...(quiz.labels ?? {}),
});
