/**
 * Theme models.
 *
 * A theme is pure data loaded from /themes/*.json. Components never contain
 * colours, fonts, asset paths or animation styles: they read them from the
 * active theme through `useQuizTheme()`.
 */

/** Available countdown renderers (see CountdownTimer). */
export const COUNTDOWN_STYLES = ['circular', 'numeric', 'progress-ring'] as const;
export type CountdownStyle = (typeof COUNTDOWN_STYLES)[number];

/** Available answer-reveal / entrance animations. */
export const REVEAL_STYLES = ['fade', 'slide', 'scale'] as const;
export type AnswerRevealStyle = (typeof REVEAL_STYLES)[number];

/** How the base background layer is painted. */
export const BACKGROUND_TYPES = ['solid', 'gradient', 'image'] as const;
export type BackgroundType = (typeof BACKGROUND_TYPES)[number];

/** Optional subtle animated layer drawn on top of the base background. */
export const BACKGROUND_EFFECTS = ['none', 'particles', 'bokeh', 'grid', 'waves'] as const;
export type BackgroundEffect = (typeof BACKGROUND_EFFECTS)[number];

export interface ThemeColors {
  primary: string;
  secondary: string;
  accent: string;
  success: string;
  background: string;
  surface: string;
  textPrimary: string;
  textSecondary: string;
  /** Optional: colour the countdown turns to in its final seconds (defaults to `accent`). */
  danger?: string;
}

/** A font file to load before rendering. `url` is relative to /public or absolute (https://...). */
export interface FontSource {
  family: string;
  url: string;
  /** CSS font-weight, e.g. "700". Defaults to "400". */
  weight?: string;
  /** CSS font-style. Defaults to "normal". */
  style?: string;
}

export interface ThemeFonts {
  /** Font family used for headings, hooks, questions and answers. */
  heading: string;
  /** Font family used for body copy (explanations, sub-hooks, labels). */
  body: string;
  /** Font files to load. Families not listed here must be installed on the render machine. */
  sources?: FontSource[];
  /** Weight used for heading text. Defaults to 800. */
  headingWeight?: number;
  /** Weight used for body text. Defaults to 400. */
  bodyWeight?: number;
}

export interface ThemeAnimation {
  /** Scene transition duration in seconds. Overrides config.timing.transitionSeconds. */
  transitionDuration: number;
  countdownStyle: CountdownStyle;
  answerRevealStyle: AnswerRevealStyle;
  /** Entrance style for intro/question elements. Defaults to `answerRevealStyle`. */
  entranceStyle?: AnswerRevealStyle;
}

export interface ThemeAssets {
  /** Background image (used when background.type is "image"). Relative to /public or absolute URL. */
  backgroundImage?: string;
  /** Logo image. Relative to /public or absolute URL. */
  logo?: string;
  /** Background music. Relative to /public or absolute URL. */
  music?: string;
}

export interface ThemeBackground {
  type: BackgroundType;
  /** Subtle motion layer. Defaults to "none". */
  effect?: BackgroundEffect;
  /** Gradient angle in degrees (gradient type). Defaults to 160. */
  gradientAngle?: number;
  /** Colours of the gradient. Defaults to [colors.background, colors.surface]. */
  gradientStops?: string[];
  /** 0-1 darkening overlay over image backgrounds to keep text legible. Defaults to 0.45. */
  overlayOpacity?: number;
  /** 0-1 strength of the effect layer. Defaults to 0.5. */
  effectIntensity?: number;
}

export interface ThemeShape {
  /** Corner radius for cards and buttons in px. Overrides config.layout.cornerRadius. */
  cornerRadius?: number;
}

/** A complete visual theme. The first four blocks match the platform specification. */
export interface Theme {
  name: string;
  colors: ThemeColors;
  fonts: ThemeFonts;
  animation: ThemeAnimation;
  assets: ThemeAssets;

  // ---- Optional extensions -------------------------------------------------
  /** Theme id; defaults to the JSON file name. */
  id?: string;
  /** Background configuration. Defaults to a gradient with no effect. */
  background?: ThemeBackground;
  shape?: ThemeShape;
}
