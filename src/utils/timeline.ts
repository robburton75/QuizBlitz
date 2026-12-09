import type { QuizVideo, Theme, Timeline, TimelineScene, TimingConfig, VideoConfig } from '../types';

/**
 * Builds the scene timeline for a quiz:
 *   Intro -> (Question N -> Answer N) x questions -> Closing
 *
 * All durations come from config (with per-question overrides from the quiz
 * data and the transition length from the theme), so video length adapts
 * automatically to the content. With the default config a 3-question quiz is
 * about 42 seconds, 5 questions 67 seconds and 10 questions 122 seconds.
 */
export const secondsToFrames = (seconds: number, fps: number): number => Math.max(1, Math.round(seconds * fps));

/**
 * Timing for a quiz of `questionCount` questions: the base `config.timing`
 * with the matching `config.timingByQuestionCount[count]` profile merged over it.
 */
export const resolveTiming = (config: VideoConfig, questionCount: number): TimingConfig => ({
  ...config.timing,
  ...(config.timingByQuestionCount?.[String(questionCount)] ?? {}),
});

/** The transition length: theme value wins over the global config value. */
export const transitionSeconds = (theme: Theme, timing: TimingConfig): number =>
  theme.animation.transitionDuration ?? timing.transitionSeconds;

export const buildTimeline = (quiz: QuizVideo, theme: Theme, config: VideoConfig): Timeline => {
  const { fps } = config.video;
  const timing = resolveTiming(config, quiz.questions.length);
  const scenes: TimelineScene[] = [];
  let cursor = 0;

  const push = (scene: Omit<TimelineScene, 'from'>) => {
    scenes.push({ ...scene, from: cursor });
    cursor += scene.durationInFrames;
  };

  push({ kind: 'intro', durationInFrames: secondsToFrames(timing.introSeconds, fps) });

  quiz.questions.forEach((question, questionIndex) => {
    const leadIn = secondsToFrames(timing.questionLeadInSeconds, fps);
    const timer = secondsToFrames(question.timerSeconds ?? timing.timerSeconds, fps);
    // A short tail after the countdown hits zero so "0" is visible before the cut.
    const tail = secondsToFrames(0.3, fps);
    push({
      kind: 'question',
      questionIndex,
      durationInFrames: leadIn + timer + tail,
      timerStartFrame: leadIn,
      timerDurationInFrames: timer,
    });
    push({
      kind: 'answer',
      questionIndex,
      durationInFrames: secondsToFrames(question.revealSeconds ?? timing.answerRevealSeconds, fps),
    });
  });

  push({ kind: 'outro', durationInFrames: secondsToFrames(timing.outroSeconds, fps) });

  return {
    scenes,
    durationInFrames: cursor,
    transitionFrames: secondsToFrames(transitionSeconds(theme, timing), fps),
  };
};
