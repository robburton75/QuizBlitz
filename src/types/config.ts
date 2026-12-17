/**
 * Global render configuration (config/video.config.json).
 *
 * Holds everything that is not content (quiz data) and not look (theme):
 * timing, sizing rules, branding switches, animation preferences, audio and
 * every piece of on-screen "chrome" text, so no copy lives in components.
 */

export const LOGO_POSITIONS = ['top-left', 'top-center', 'top-right', 'bottom-left', 'bottom-center', 'bottom-right'] as const;
export type LogoPosition = (typeof LOGO_POSITIONS)[number];

export const SCENE_TRANSITIONS = ['fade', 'slide', 'scale', 'none'] as const;
export type SceneTransition = (typeof SCENE_TRANSITIONS)[number];

export const EASINGS = ['linear', 'ease', 'ease-in', 'ease-out', 'ease-in-out', 'back-out', 'bounce'] as const;
export type EasingName = (typeof EASINGS)[number];

export interface VideoFormatConfig {
  width: number;
  height: number;
  fps: number;
}

export interface TimingConfig {
  /** Intro screen length in seconds. */
  introSeconds: number;
  /** Time the question is on screen before the countdown starts. */
  questionLeadInSeconds: number;
  /** Default countdown length in seconds (per-question override: QuizQuestion.timerSeconds). */
  timerSeconds: number;
  /** Default answer reveal length (per-question override: QuizQuestion.revealSeconds). */
  answerRevealSeconds: number;
  /** Closing screen length in seconds. */
  outroSeconds: number;
  /** Default scene transition length (a theme's animation.transitionDuration wins). */
  transitionSeconds: number;
}

/** Bounds for auto-fitted text. Text is sized as large as possible inside these bounds. */
export interface FontSizeRule {
  minSize: number;
  maxSize: number;
  maxLines: number;
  /** Line height multiplier. */
  lineHeight: number;
}

export type TextRole =
  | 'hook'
  | 'subHook'
  | 'question'
  | 'option'
  | 'answer'
  | 'explanation'
  | 'funFact'
  | 'closing'
  | 'closingSub'
  | 'cta'
  | 'label';

export interface TypographyConfig {
  /** Appended after every theme font family as a fallback stack. */
  fallbackFontStack: string;
  rules: Record<TextRole, FontSizeRule>;
}

export interface BrandingConfig {
  /** Brand name, used as the logo's accessible text (e.g. "QuizBlitz"). */
  brandName: string;
  showLogo: boolean;
  logoPosition: LogoPosition;
  /** Logo height in px for the corner overlay. */
  logoHeight: number;
  logoOpacity: number;
  /** Show the large centred logo on the intro screen. */
  showLogoOnIntro: boolean;
  /** Show the large centred logo on the closing screen. */
  showLogoOnOutro: boolean;
  /** Optional social handle shown next to the corner logo and on the outro. */
  handle?: string;
  /** Optional brand strapline shown under the logo on the closing screen (e.g. "Think fast. Answer faster."). */
  strapline?: string;
}

export interface AnimationConfig {
  sceneTransition: SceneTransition;
  easing: EasingName;
  /** Delay between staggered elements (e.g. answer options) in seconds. */
  staggerSeconds: number;
  /** Duration of an element entrance in seconds. */
  entranceSeconds: number;
  enableBackgroundMotion: boolean;
  enableCountdownPulse: boolean;
  /** The countdown pulses during its final N seconds. */
  pulseFinalSeconds: number;
  /** Pulse the call-to-action on the closing screen. */
  enableCtaPulse: boolean;
}

/** One track in the background-music library. */
export interface MusicTrack {
  /** Short id, used in render jobs (`"music": "<id>"`) and reports. */
  id: string;
  /** Audio file, relative to /public or an absolute URL. */
  file: string;
  /** Display title. */
  title?: string;
}

export type MusicSelection = 'rotate' | 'theme';

export interface AudioConfig {
  enableMusic: boolean;
  /** 0-1 */
  musicVolume: number;
  fadeInSeconds: number;
  fadeOutSeconds: number;
  /**
   * How each video's music is chosen:
   * - "rotate" (default): one track from `musicLibrary` per video, taking turns
   *   in batch order so neighbouring videos sound different;
   * - "theme": always the theme's `assets.music`.
   */
  musicSelection?: MusicSelection;
  /** Tracks the rotation picks from. Empty or missing = use the theme's music. */
  musicLibrary?: MusicTrack[];
}

export interface SafeArea {
  top: number;
  right: number;
  bottom: number;
  left: number;
}

export interface LayoutConfig {
  /** Padding that keeps content clear of TikTok / Reels / Shorts UI overlays. */
  safeArea: SafeArea;
  cornerRadius: number;
  /** Gap between stacked elements in px. */
  gap: number;
  /** Diameter / size of the countdown timer in px. */
  timerSize: number;
  /** Size of the success indicator on the answer reveal in px. */
  successIconSize: number;
  /** Height of the large logo on intro / closing screens in px. */
  heroLogoHeight: number;
}

/**
 * Every piece of on-screen text that is not quiz content.
 * Templates support `{current}`, `{total}` and `{seconds}` placeholders.
 */
export interface LabelConfig {
  /** e.g. "Question {current} of {total}" */
  questionCounter: string;
  /** Heading above the correct answer on the reveal screen. */
  correctAnswer: string;
  /** Heading of the fun-fact box. */
  funFact: string;
  /** Markers in front of options, e.g. ["A", "B", "C", "D"]. */
  optionMarkers: string[];
  /** Optional text shown while the timer runs, e.g. "Answer before time runs out!" (empty = hidden). */
  timerHint: string;
  /** Shown before the difficulty on the intro, e.g. "Difficulty:" (empty = hidden). */
  difficultyPrefix: string;
}

/** Rules about how many questions a quiz may contain. */
export interface QuestionRulesConfig {
  /**
   * Question counts the renderer accepts, e.g. [3, 5, 10].
   * An empty array accepts any count of 1 or more.
   */
  allowedCounts: number[];
}

export interface VideoConfig {
  video: VideoFormatConfig;
  /** Base timing, used as-is unless a profile below matches the quiz's question count. */
  timing: TimingConfig;
  /**
   * Optional timing profiles keyed by question count ("5", "10", ...). The
   * matching profile is merged over `timing`, so longer quizzes can use
   * shorter timers and reveals to keep the video a sensible length.
   */
  timingByQuestionCount?: Record<string, Partial<TimingConfig>>;
  questions: QuestionRulesConfig;
  typography: TypographyConfig;
  branding: BrandingConfig;
  animation: AnimationConfig;
  audio: AudioConfig;
  layout: LayoutConfig;
  labels: LabelConfig;
}

/** Recursive partial used for config overrides in render jobs. */
export type DeepPartial<T> = {
  [K in keyof T]?: T[K] extends (infer U)[] ? U[] : T[K] extends object ? DeepPartial<T[K]> : T[K];
};
