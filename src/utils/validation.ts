import {
  BACKGROUND_EFFECTS,
  BACKGROUND_TYPES,
  COUNTDOWN_STYLES,
  EASINGS,
  LOGO_POSITIONS,
  REVEAL_STYLES,
  SCENE_TRANSITIONS,
  type MusicSelection,
  type QuizCompositionProps,
  type QuizVideo,
  type TextRole,
  type Theme,
  type VideoConfig,
} from '../types';

/**
 * Runtime validation for externally supplied JSON.
 *
 * Quiz data, themes and config are expected to come from automation (SQL
 * exports, APIs...), so they are checked at the boundary with precise,
 * path-based error messages. Every problem is collected, then reported at once.
 */

export class ValidationError extends Error {
  constructor(
    public readonly source: string,
    public readonly issues: string[],
  ) {
    super(`Invalid ${source}:\n  - ${issues.join('\n  - ')}`);
    this.name = 'ValidationError';
  }
}

type Issues = string[];

const MUSIC_SELECTIONS: readonly MusicSelection[] = ['rotate', 'theme'];

const isObject = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);

const str = (issues: Issues, obj: Record<string, unknown>, key: string, path: string, optional = false) => {
  const v = obj[key];
  if (v === undefined || v === null) {
    if (!optional) issues.push(`${path}.${key} is required`);
    return;
  }
  if (typeof v !== 'string') issues.push(`${path}.${key} must be a string`);
  else if (!optional && v.trim() === '') issues.push(`${path}.${key} must not be empty`);
};

const num = (issues: Issues, obj: Record<string, unknown>, key: string, path: string, min = 0, optional = false) => {
  const v = obj[key];
  if (v === undefined || v === null) {
    if (!optional) issues.push(`${path}.${key} is required`);
    return;
  }
  if (typeof v !== 'number' || Number.isNaN(v)) issues.push(`${path}.${key} must be a number`);
  else if (v < min) issues.push(`${path}.${key} must be >= ${min}`);
};

const bool = (issues: Issues, obj: Record<string, unknown>, key: string, path: string) => {
  if (typeof obj[key] !== 'boolean') issues.push(`${path}.${key} must be true or false`);
};

const oneOf = (
  issues: Issues,
  obj: Record<string, unknown>,
  key: string,
  path: string,
  allowed: readonly string[],
  optional = false,
) => {
  const v = obj[key];
  if (v === undefined && optional) return;
  if (typeof v !== 'string' || !allowed.includes(v)) {
    issues.push(`${path}.${key} must be one of: ${allowed.join(', ')} (got ${JSON.stringify(v)})`);
  }
};

const section = (issues: Issues, obj: Record<string, unknown>, key: string, path: string, optional = false) => {
  const v = obj[key];
  if (v === undefined && optional) return null;
  if (!isObject(v)) {
    issues.push(`${path}.${key} must be an object`);
    return null;
  }
  return v;
};

/** Validates quiz content. Returns the typed quiz or throws ValidationError. */
export const validateQuiz = (input: unknown, source = 'quiz'): QuizVideo => {
  const issues: Issues = [];
  if (!isObject(input)) throw new ValidationError(source, ['root must be an object']);

  str(issues, input, 'category', 'quiz');
  str(issues, input, 'difficulty', 'quiz');
  str(issues, input, 'id', 'quiz', true);
  str(issues, input, 'theme', 'quiz', true);

  const intro = section(issues, input, 'intro', 'quiz');
  if (intro) {
    str(issues, intro, 'hook', 'quiz.intro');
    str(issues, intro, 'subHook', 'quiz.intro', true);
  }
  const outro = section(issues, input, 'outro', 'quiz');
  if (outro) {
    str(issues, outro, 'closingMessage', 'quiz.outro');
    str(issues, outro, 'closingSubMessage', 'quiz.outro', true);
    str(issues, outro, 'callToAction', 'quiz.outro', true);
  }
  if (input.labels !== undefined && !isObject(input.labels)) issues.push('quiz.labels must be an object');

  const questions = input.questions;
  if (!Array.isArray(questions) || questions.length === 0) {
    issues.push('quiz.questions must be a non-empty array');
  } else {
    questions.forEach((q, i) => {
      const path = `quiz.questions[${i}]`;
      if (!isObject(q)) {
        issues.push(`${path} must be an object`);
        return;
      }
      str(issues, q, 'question', path);
      str(issues, q, 'correctAnswer', path);
      str(issues, q, 'explanation', path, true);
      str(issues, q, 'funFact', path, true);
      num(issues, q, 'timerSeconds', path, 1, true);
      num(issues, q, 'revealSeconds', path, 1, true);
      const options = q.options;
      if (!Array.isArray(options) || options.length < 2 || options.length > 4) {
        issues.push(`${path}.options must be an array of 2-4 strings`);
      } else if (options.some((o) => typeof o !== 'string' || o.trim() === '')) {
        issues.push(`${path}.options must only contain non-empty strings`);
      } else if (typeof q.correctAnswer === 'string' && !options.includes(q.correctAnswer)) {
        issues.push(`${path}.correctAnswer "${q.correctAnswer}" is not one of the options`);
      }
    });
  }

  if (issues.length) throw new ValidationError(source, issues);
  return input as unknown as QuizVideo;
};

/** Validates a theme. Returns the typed theme or throws ValidationError. */
export const validateTheme = (input: unknown, source = 'theme'): Theme => {
  const issues: Issues = [];
  if (!isObject(input)) throw new ValidationError(source, ['root must be an object']);

  str(issues, input, 'name', 'theme');
  const colors = section(issues, input, 'colors', 'theme');
  if (colors) {
    for (const key of ['primary', 'secondary', 'accent', 'success', 'background', 'surface', 'textPrimary', 'textSecondary']) {
      str(issues, colors, key, 'theme.colors');
    }
    str(issues, colors, 'danger', 'theme.colors', true);
  }
  const fonts = section(issues, input, 'fonts', 'theme');
  if (fonts) {
    str(issues, fonts, 'heading', 'theme.fonts');
    str(issues, fonts, 'body', 'theme.fonts');
    num(issues, fonts, 'headingWeight', 'theme.fonts', 100, true);
    num(issues, fonts, 'bodyWeight', 'theme.fonts', 100, true);
    if (fonts.sources !== undefined) {
      if (!Array.isArray(fonts.sources)) issues.push('theme.fonts.sources must be an array');
      else
        fonts.sources.forEach((s, i) => {
          if (!isObject(s)) issues.push(`theme.fonts.sources[${i}] must be an object`);
          else {
            str(issues, s, 'family', `theme.fonts.sources[${i}]`);
            str(issues, s, 'url', `theme.fonts.sources[${i}]`);
          }
        });
    }
  }
  const animation = section(issues, input, 'animation', 'theme');
  if (animation) {
    num(issues, animation, 'transitionDuration', 'theme.animation');
    oneOf(issues, animation, 'countdownStyle', 'theme.animation', COUNTDOWN_STYLES);
    oneOf(issues, animation, 'answerRevealStyle', 'theme.animation', REVEAL_STYLES);
    oneOf(issues, animation, 'entranceStyle', 'theme.animation', REVEAL_STYLES, true);
  }
  const assets = section(issues, input, 'assets', 'theme');
  if (assets) {
    for (const key of ['backgroundImage', 'logo', 'music']) str(issues, assets, key, 'theme.assets', true);
  }
  const background = section(issues, input, 'background', 'theme', true);
  if (background) {
    oneOf(issues, background, 'type', 'theme.background', BACKGROUND_TYPES);
    oneOf(issues, background, 'effect', 'theme.background', BACKGROUND_EFFECTS, true);
    num(issues, background, 'gradientAngle', 'theme.background', -360, true);
    num(issues, background, 'overlayOpacity', 'theme.background', 0, true);
    num(issues, background, 'effectIntensity', 'theme.background', 0, true);
    if (background.type === 'image' && assets && !assets.backgroundImage) {
      issues.push('theme.background.type is "image" but theme.assets.backgroundImage is missing');
    }
  }

  if (issues.length) throw new ValidationError(source, issues);
  return input as unknown as Theme;
};

const TEXT_ROLES: TextRole[] = [
  'hook',
  'subHook',
  'question',
  'option',
  'answer',
  'explanation',
  'funFact',
  'closing',
  'closingSub',
  'cta',
  'label',
];

/** Validates the global render config. Returns the typed config or throws ValidationError. */
export const validateConfig = (input: unknown, source = 'config'): VideoConfig => {
  const issues: Issues = [];
  if (!isObject(input)) throw new ValidationError(source, ['root must be an object']);

  const video = section(issues, input, 'video', 'config');
  if (video) for (const k of ['width', 'height', 'fps']) num(issues, video, k, 'config.video', 1);

  const timing = section(issues, input, 'timing', 'config');
  if (timing) {
    for (const k of ['introSeconds', 'questionLeadInSeconds', 'timerSeconds', 'answerRevealSeconds', 'outroSeconds', 'transitionSeconds']) {
      num(issues, timing, k, 'config.timing');
    }
  }

  const TIMING_KEYS = ['introSeconds', 'questionLeadInSeconds', 'timerSeconds', 'answerRevealSeconds', 'outroSeconds', 'transitionSeconds'];
  const profiles = section(issues, input, 'timingByQuestionCount', 'config', true);
  if (profiles) {
    for (const [count, profile] of Object.entries(profiles)) {
      const path = `config.timingByQuestionCount.${count}`;
      if (!/^[1-9]\d*$/.test(count)) issues.push(`${path}: key must be a question count such as "5"`);
      if (!isObject(profile)) {
        issues.push(`${path} must be an object`);
        continue;
      }
      for (const key of Object.keys(profile)) {
        if (!TIMING_KEYS.includes(key)) issues.push(`${path}.${key} is not a timing setting (use: ${TIMING_KEYS.join(', ')})`);
        else num(issues, profile, key, path);
      }
    }
  }

  const questionRules = section(issues, input, 'questions', 'config');
  if (questionRules) {
    const counts = questionRules.allowedCounts;
    if (!Array.isArray(counts) || counts.some((c) => !Number.isInteger(c) || (c as number) < 1)) {
      issues.push('config.questions.allowedCounts must be an array of whole numbers >= 1 (empty = any count)');
    }
  }

  const typography = section(issues, input, 'typography', 'config');
  if (typography) {
    if (typeof typography.fallbackFontStack !== 'string') issues.push('config.typography.fallbackFontStack must be a string');
    const rules = section(issues, typography, 'rules', 'config.typography');
    if (rules) {
      for (const role of TEXT_ROLES) {
        const rule = section(issues, rules, role, 'config.typography.rules');
        if (rule) {
          const path = `config.typography.rules.${role}`;
          num(issues, rule, 'minSize', path, 1);
          num(issues, rule, 'maxSize', path, 1);
          num(issues, rule, 'maxLines', path, 1);
          num(issues, rule, 'lineHeight', path, 0.5);
          if (typeof rule.minSize === 'number' && typeof rule.maxSize === 'number' && rule.minSize > rule.maxSize) {
            issues.push(`${path}.minSize must be <= maxSize`);
          }
        }
      }
    }
  }

  const branding = section(issues, input, 'branding', 'config');
  if (branding) {
    str(issues, branding, 'brandName', 'config.branding');
    bool(issues, branding, 'showLogo', 'config.branding');
    bool(issues, branding, 'showLogoOnIntro', 'config.branding');
    bool(issues, branding, 'showLogoOnOutro', 'config.branding');
    oneOf(issues, branding, 'logoPosition', 'config.branding', LOGO_POSITIONS);
    num(issues, branding, 'logoHeight', 'config.branding', 1);
    num(issues, branding, 'logoOpacity', 'config.branding');
    str(issues, branding, 'handle', 'config.branding', true);
    str(issues, branding, 'strapline', 'config.branding', true);
  }

  const animation = section(issues, input, 'animation', 'config');
  if (animation) {
    oneOf(issues, animation, 'sceneTransition', 'config.animation', SCENE_TRANSITIONS);
    oneOf(issues, animation, 'easing', 'config.animation', EASINGS);
    num(issues, animation, 'staggerSeconds', 'config.animation');
    num(issues, animation, 'entranceSeconds', 'config.animation');
    num(issues, animation, 'pulseFinalSeconds', 'config.animation');
    bool(issues, animation, 'enableBackgroundMotion', 'config.animation');
    bool(issues, animation, 'enableCountdownPulse', 'config.animation');
    bool(issues, animation, 'enableCtaPulse', 'config.animation');
  }

  const audio = section(issues, input, 'audio', 'config');
  if (audio) {
    bool(issues, audio, 'enableMusic', 'config.audio');
    for (const k of ['musicVolume', 'fadeInSeconds', 'fadeOutSeconds']) num(issues, audio, k, 'config.audio');
    oneOf(issues, audio, 'musicSelection', 'config.audio', MUSIC_SELECTIONS, true);
    const library = audio.musicLibrary;
    if (library !== undefined) {
      if (!Array.isArray(library)) issues.push('config.audio.musicLibrary must be an array');
      else {
        const ids = new Set<string>();
        library.forEach((track, i) => {
          const at = `config.audio.musicLibrary[${i}]`;
          if (!isObject(track)) return void issues.push(`${at} must be an object`);
          str(issues, track, 'id', at);
          str(issues, track, 'file', at);
          str(issues, track, 'title', at, true);
          if (typeof track.id === 'string' && ids.has(track.id)) issues.push(`${at}.id "${track.id}" is used twice`);
          if (typeof track.id === 'string') ids.add(track.id);
        });
      }
    }
  }

  const layout = section(issues, input, 'layout', 'config');
  if (layout) {
    const safe = section(issues, layout, 'safeArea', 'config.layout');
    if (safe) for (const k of ['top', 'right', 'bottom', 'left']) num(issues, safe, k, 'config.layout.safeArea');
    num(issues, layout, 'cornerRadius', 'config.layout');
    for (const k of ['gap', 'timerSize', 'successIconSize', 'heroLogoHeight']) num(issues, layout, k, 'config.layout');
  }

  const labels = section(issues, input, 'labels', 'config');
  if (labels) {
    for (const k of ['questionCounter', 'correctAnswer', 'funFact', 'timerHint', 'difficultyPrefix']) {
      if (typeof labels[k] !== 'string') issues.push(`config.labels.${k} must be a string`);
    }
    if (!Array.isArray(labels.optionMarkers) || labels.optionMarkers.length < 4) {
      issues.push('config.labels.optionMarkers must be an array of at least 4 strings');
    }
  }

  if (issues.length) throw new ValidationError(source, issues);
  return input as unknown as VideoConfig;
};

/**
 * Checks the quiz's question count against config.questions.allowedCounts.
 * Returns the quiz unchanged or throws ValidationError.
 */
export const validateQuestionCount = (quiz: QuizVideo, config: VideoConfig, source = 'quiz'): QuizVideo => {
  const allowed = config.questions.allowedCounts;
  const count = quiz.questions.length;
  if (allowed.length > 0 && !allowed.includes(count)) {
    throw new ValidationError(source, [
      `quiz has ${count} question(s) but config.questions.allowedCounts only allows: ${allowed.join(', ')}`,
    ]);
  }
  return quiz;
};

/** Validates a complete composition props object. */
export const validateProps = (props: QuizCompositionProps): QuizCompositionProps => {
  const config = validateConfig(props.config);
  if (props.music !== undefined && typeof props.music !== 'string') {
    throw new ValidationError('props', ['music must be a string (an audio file path or URL)']);
  }
  return {
    quiz: validateQuestionCount(validateQuiz(props.quiz), config),
    theme: validateTheme(props.theme),
    config,
    ...(props.music === undefined ? {} : { music: props.music }),
  };
};
