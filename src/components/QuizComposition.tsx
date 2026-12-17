import React, { useMemo } from 'react';
import { Html5Audio, interpolate, Sequence, useVideoConfig } from 'remotion';
import '../styles/global.css';
import type { QuizCompositionProps } from '../types';
import { resolveAsset } from '../utils/assets';
import { selectMusic } from '../utils/music';
import { buildTimeline } from '../utils/timeline';
import { resolveLabels } from '../utils/themeResolver';
import { AnimatedBackground } from './AnimatedBackground';
import { AnswerReveal } from './AnswerReveal';
import { ClosingScreen } from './ClosingScreen';
import { IntroScreen } from './IntroScreen';
import { QuestionScreen } from './QuestionScreen';
import { ThemeProvider } from './ThemeProvider';

/**
 * QuizComposition
 *
 * Top-level video. Consumes a single JSON-serialisable props object
 * ({ quiz, theme, config }) and lays out:
 *
 *   Intro -> Question 1 -> Answer 1 -> ... -> Question N -> Answer N -> Closing
 *
 * on a timeline computed from config. The background and music span the whole
 * video so they stay continuous across scene cuts. Music fades in and out over
 * config.audio.fadeInSeconds / fadeOutSeconds and loops if the video is longer
 * than the track.
 */
export const QuizComposition: React.FC<QuizCompositionProps> = ({ quiz, theme, config, music: musicProp }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const timeline = useMemo(() => buildTimeline(quiz, theme, config), [quiz, theme, config]);
  const labels = useMemo(() => resolveLabels(config, quiz), [config, quiz]);
  // The render scripts pass the rotation's pick; otherwise choose one here (see utils/music.ts).
  const music = config.audio.enableMusic ? resolveAsset(musicProp ?? selectMusic(quiz, theme, config)?.file) : null;
  const total = quiz.questions.length;

  return (
    <ThemeProvider theme={theme} config={config} labels={labels}>
      <AnimatedBackground />

      {timeline.scenes.map((scene) => {
        const key = `${scene.kind}-${scene.questionIndex ?? 0}`;
        const common = { durationInFrames: scene.durationInFrames, transitionFrames: timeline.transitionFrames };
        const question = scene.questionIndex !== undefined ? quiz.questions[scene.questionIndex] : undefined;
        return (
          <Sequence key={key} from={scene.from} durationInFrames={scene.durationInFrames} name={key}>
            {scene.kind === 'intro' ? <IntroScreen quiz={quiz} {...common} /> : null}
            {scene.kind === 'question' && question ? (
              <QuestionScreen
                question={question}
                index={scene.questionIndex ?? 0}
                total={total}
                timerStartFrame={scene.timerStartFrame ?? 0}
                timerDurationInFrames={scene.timerDurationInFrames ?? fps}
                {...common}
              />
            ) : null}
            {scene.kind === 'answer' && question ? (
              <AnswerReveal question={question} index={scene.questionIndex ?? 0} total={total} {...common} />
            ) : null}
            {scene.kind === 'outro' ? <ClosingScreen outro={quiz.outro} {...common} /> : null}
          </Sequence>
        );
      })}

      {music ? (
        <Html5Audio
          src={music}
          loop
          volume={(f) =>
            interpolate(
              f,
              [0, config.audio.fadeInSeconds * fps + 1, durationInFrames - config.audio.fadeOutSeconds * fps - 1, durationInFrames],
              [0, config.audio.musicVolume, config.audio.musicVolume, 0],
              { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' },
            )
          }
        />
      ) : null}
    </ThemeProvider>
  );
};
