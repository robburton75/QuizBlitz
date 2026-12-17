import type { VideoConfig } from './config';
import type { QuizVideo } from './quiz';
import type { Theme } from './theme';

/**
 * Props of the QuizVideo composition: the complete, self-contained render job.
 *
 * Declared as a `type` (not an interface) so it satisfies Remotion's
 * `Record<string, unknown>` constraint for input props. Anything able to
 * produce this JSON (a SQL export, an API, a CMS) can render a video with
 * `npx remotion render QuizVideo out.mp4 --props=job.json` and no code change.
 */
export type QuizCompositionProps = {
  quiz: QuizVideo;
  theme: Theme;
  config: VideoConfig;
  /**
   * Optional: the background-music file for this video (relative to /public
   * or an absolute URL). The render scripts fill this in from the rotation;
   * without it the composition picks a track itself (see utils/music.ts).
   */
  music?: string;
};

/** Discriminated scene kinds used by the timeline. */
export type SceneKind = 'intro' | 'question' | 'answer' | 'outro';

/** A scene placed on the timeline, in frames. */
export interface TimelineScene {
  kind: SceneKind;
  /** First frame of the scene. */
  from: number;
  durationInFrames: number;
  /** Zero-based question index for question/answer scenes. */
  questionIndex?: number;
  /** For question scenes: frame (relative to scene start) at which the countdown starts. */
  timerStartFrame?: number;
  /** For question scenes: countdown length in frames. */
  timerDurationInFrames?: number;
}

export interface Timeline {
  scenes: TimelineScene[];
  durationInFrames: number;
  /** Transition length in frames shared by every scene. */
  transitionFrames: number;
}
