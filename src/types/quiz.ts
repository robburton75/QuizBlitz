import type { LabelConfig } from './config';

/**
 * Quiz content models.
 *
 * These interfaces describe the *content* of a quiz video. They contain no
 * styling information at all: how a quiz looks is decided by a {@link Theme}
 * and the global {@link VideoConfig}. The core interfaces match the platform
 * specification exactly; everything after the core fields is an optional,
 * backwards-compatible extension so that automation (e.g. a SQL export) can
 * keep emitting the minimal shape.
 */

/** A single multiple-choice question. */
export interface QuizQuestion {
  /** The question text shown on screen. Any length; the layout auto-scales. */
  question: string;
  /** Answer options (the layout is designed for 3, and supports 2-4). */
  options: string[];
  /** Must exactly match one entry of `options`. */
  correctAnswer: string;
  /** Short explanation shown on the answer-reveal screen. Optional: without it the reveal shows just the answer. */
  explanation?: string;

  // ---- Optional extensions -------------------------------------------------
  /** Optional fun fact shown under the explanation on the reveal screen. */
  funFact?: string;
  /** Per-question countdown override in seconds (defaults to config timing). */
  timerSeconds?: number;
  /** Per-question reveal duration override in seconds. */
  revealSeconds?: number;
}

/** Content for the opening "hook" screen. */
export interface IntroContent {
  /** Main hook, e.g. "95% Fail This Geography Quiz". */
  hook: string;
  /** Optional supporting line under the hook. */
  subHook?: string;
}

/** Content for the closing engagement screen. No scores are ever shown. */
export interface OutroContent {
  /** Main closing line, e.g. "How Did You Do?". */
  closingMessage: string;
  /** Secondary engagement line, e.g. "Let Us Know In The Comments". */
  closingSubMessage?: string;
  /** Call to action, e.g. "Follow For More Daily Quizzes". */
  callToAction?: string;
}

/** A complete quiz video definition: the only thing the renderer needs as content. */
export interface QuizVideo {
  /** Display category, e.g. "Geography". Also used to pick a theme when `theme` is absent. */
  category: string;
  /** Display difficulty, e.g. "Hard". Free text. */
  difficulty: string;
  intro: IntroContent;
  questions: QuizQuestion[];
  outro: OutroContent;

  // ---- Optional extensions -------------------------------------------------
  /** Stable identifier, used for output file names. Defaults to the data file name. */
  id?: string;
  /** Theme id (file name in /themes without .json). Defaults to a slug of `category`. */
  theme?: string;
  /** Per-quiz overrides of the on-screen labels (useful for localisation). */
  labels?: Partial<LabelConfig>;
}
