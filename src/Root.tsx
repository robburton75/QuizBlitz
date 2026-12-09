import React from 'react';
import { Composition, type CalculateMetadataFunction } from 'remotion';
import { QuizComposition } from './components/QuizComposition';
import { defaultConfig } from './config';
import { quizzes, themes } from './registry';
import type { QuizCompositionProps } from './types';
import { buildTimeline } from './utils/timeline';
import { resolveThemeForQuiz } from './utils/themeResolver';
import { validateProps } from './utils/validation';

/**
 * Derives duration, fps and size from the props, so any quiz / theme /
 * config combination passed via --props or the render script gets the right
 * length automatically. Props are validated here so bad data fails before
 * a single frame renders.
 */
const calculateMetadata: CalculateMetadataFunction<QuizCompositionProps> = ({ props }) => {
  const valid = validateProps(props);
  const timeline = buildTimeline(valid.quiz, valid.theme, valid.config);
  return {
    props: valid,
    durationInFrames: timeline.durationInFrames,
    fps: valid.config.video.fps,
    width: valid.config.video.width,
    height: valid.config.video.height,
  };
};

const toCompositionId = (value: string): string => value.replace(/[^a-zA-Z0-9-]/g, '-');

const propsFor = (quizId: string): QuizCompositionProps => {
  const entry = quizzes.find((q) => q.id === quizId) ?? quizzes[0];
  if (!entry) {
    throw new Error('No quiz files found in /data. Add at least one quiz JSON file.');
  }
  return {
    quiz: entry.quiz,
    theme: resolveThemeForQuiz(entry.quiz, themes, 'generalknowledge'),
    config: defaultConfig,
  };
};

export const RemotionRoot: React.FC = () => {
  const { width, height, fps } = defaultConfig.video;
  const fallbackProps = propsFor(quizzes[0]?.id ?? '');
  return (
    <>
      {/*
        Generic entry point used by automation:
        npx remotion render QuizVideo out/video.mp4 --props=job.json
      */}
      <Composition
        id="QuizVideo"
        component={QuizComposition}
        width={width}
        height={height}
        fps={fps}
        durationInFrames={1}
        defaultProps={fallbackProps}
        calculateMetadata={calculateMetadata}
      />

      {/* One preview per sample quiz in /data, themed automatically. */}
      {quizzes.map(({ id }) => (
        <Composition
          key={id}
          id={toCompositionId(`Quiz-${id}`)}
          component={QuizComposition}
          width={width}
          height={height}
          fps={fps}
          durationInFrames={1}
          defaultProps={propsFor(id)}
          calculateMetadata={calculateMetadata}
        />
      ))}

      {/* The first sample quiz rendered in every theme, to compare themes side by side. */}
      {Object.entries(themes).map(([themeId, theme]) => (
        <Composition
          key={`theme-${themeId}`}
          id={toCompositionId(`Theme-${themeId}`)}
          component={QuizComposition}
          width={width}
          height={height}
          fps={fps}
          durationInFrames={1}
          defaultProps={{ ...fallbackProps, theme }}
          calculateMetadata={calculateMetadata}
        />
      ))}
    </>
  );
};
