import React, { useMemo } from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import type { QuizQuestion } from '../types';
import { entrance, progress } from '../utils/animation';
import {
  CARD_BORDER,
  CARD_PADDING_X,
  CARD_PADDING_Y,
  cardTextWidth,
  getLayoutMetrics,
  HEADER_HEIGHT,
  OPTION_MARKER_GAP,
  OPTION_MARKER_SIZE,
  OPTION_PADDING_X,
  OPTION_PADDING_Y,
  optionTextWidth as getOptionTextWidth,
} from '../utils/layout';
import { CountdownTimer } from './CountdownTimer';
import { FittedText, measureFitted, measureFittedHeight } from './FittedText';
import { QuestionHeader } from './QuestionHeader';
import { SceneContainer } from './SceneContainer';
import { useQuizTheme } from './ThemeProvider';

/**
 * QuestionScreen
 *
 * Question number + progress, the question (auto-scaled to its box), the
 * answer options (staggered entrance) and the countdown timer. Space is
 * budgeted top-down so even very long questions and options cannot overflow.
 */
export interface QuestionScreenProps {
  question: QuizQuestion;
  index: number;
  total: number;
  durationInFrames: number;
  transitionFrames: number;
  timerStartFrame: number;
  timerDurationInFrames: number;
}

const OPTION_GAP = 24;
const HINT_HEIGHT = 44;
/** Maximum share of the flexible space the question may reserve before options are sized. */
const QUESTION_MAX_SHARE = 0.5;

/**
 * Widescreen frames (e.g. 1920x1080 for regular YouTube uploads) put the question and timer in a left
 * column and the options in a right column; portrait frames stack everything.
 */
export const QuestionScreen: React.FC<QuestionScreenProps> = (props) => {
  const { config } = useQuizTheme();
  return config.video.width > config.video.height ? <LandscapeQuestion {...props} /> : <PortraitQuestion {...props} />;
};

const PortraitQuestion: React.FC<QuestionScreenProps> = ({
  question,
  index,
  total,
  durationInFrames,
  transitionFrames,
  timerStartFrame,
  timerDurationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const themeContext = useQuizTheme();
  const { config, labels, entranceStyle, radius } = themeContext;
  const { animation, layout } = config;

  const metrics = getLayoutMetrics(config, true);
  const entranceFrames = animation.entranceSeconds * fps;
  const stagger = animation.staggerSeconds * fps;

  // ---- Vertical budget -------------------------------------------------------
  // Fixed blocks first (header, timer, gaps), then options get as much as they
  // need without starving the question of its minimum, and the question gets
  // everything that is left.
  const hint = labels.timerHint.trim();
  const timerBlock = layout.timerSize + (hint ? HINT_HEIGHT + 12 : 0);
  const fixedHeight = HEADER_HEIGHT + timerBlock + layout.gap * 3 + CARD_PADDING_Y * 2 + CARD_BORDER * 2;
  const questionWidth = cardTextWidth(metrics.contentWidth);
  // The question is the priority: reserve its natural height at the minimum
  // font size, capped at a share of the flexible space so options still fit.
  const flexibleHeight = metrics.contentHeight - fixedHeight;
  const questionRule = config.typography.rules.question;
  const questionMinHeight = measureFittedHeight(
    themeContext,
    {
      text: question.question,
      role: 'question',
      font: 'heading',
      maxWidth: questionWidth,
      maxHeight: flexibleHeight * QUESTION_MAX_SHARE,
      ruleOverride: { maxSize: questionRule.minSize, maxLines: Number.MAX_SAFE_INTEGER },
    },
  );
  const optionCount = question.options.length;
  const optionChrome = OPTION_PADDING_Y * 2 + CARD_BORDER * 2;
  const optionsBudget = metrics.contentHeight - fixedHeight - questionMinHeight - OPTION_GAP * (optionCount - 1);
  // Never squeeze an option below two lines at the minimum size (or the marker height).
  const optionRule = config.typography.rules.option;
  const optionFloor = Math.max(
    OPTION_MARKER_SIZE,
    Math.ceil(Math.min(2, optionRule.maxLines) * optionRule.minSize * optionRule.lineHeight),
  );
  const optionTextMaxHeight = Math.max(optionFloor, Math.floor(optionsBudget / optionCount) - optionChrome);

  const optionTextWidth = getOptionTextWidth(metrics.contentWidth);
  // All options share one font size (the smallest that every option needs),
  // so the answer list looks uniform.
  const optionFits = question.options.map((option) =>
    measureFitted(themeContext, {
      text: option,
      role: 'option',
      font: 'heading',
      maxWidth: optionTextWidth,
      maxHeight: optionTextMaxHeight,
    }),
  );
  const sharedOptionSize = Math.min(...optionFits.map((f) => f.fontSize));
  const optionRuleOverride = useMemo(() => ({ maxSize: sharedOptionSize }), [sharedOptionSize]);
  const optionHeights = question.options.map(
    (option) =>
      Math.max(
        OPTION_MARKER_SIZE,
        measureFittedHeight(themeContext, {
          text: option,
          role: 'option',
          font: 'heading',
          maxWidth: optionTextWidth,
          maxHeight: optionTextMaxHeight,
          ruleOverride: optionRuleOverride,
        }),
      ) + optionChrome,
  );
  const optionsHeight = optionHeights.reduce((a, b) => a + b, 0) + OPTION_GAP * (optionCount - 1);
  // If the question still doesn't get its reserved height, shrink the timer
  // (down to 60% of its configured size) to hand that space to the question.
  const deficit = Math.max(0, questionMinHeight - (flexibleHeight - optionsHeight));
  const timerSize = Math.round(Math.max(layout.timerSize * 0.6, layout.timerSize - deficit));
  const questionMaxHeight = flexibleHeight - optionsHeight + (layout.timerSize - timerSize);

  // ---- Timeline --------------------------------------------------------------
  const timerProgress = progress(frame, timerStartFrame, timerDurationInFrames);
  const optionsStart = stagger * 3;

  return (
    <SceneContainer durationInFrames={durationInFrames} transitionFrames={transitionFrames} showLogoOverlay>
      <div style={{ height: HEADER_HEIGHT, ...entrance({ frame, delay: 0, duration: entranceFrames, style: 'fade', easing: animation.easing }) }}>
        <QuestionHeader index={index} total={total} progress={timerProgress} answered={false} width={metrics.contentWidth} />
      </div>

      <div
        className="card"
        style={{
          padding: `${CARD_PADDING_Y}px ${CARD_PADDING_X}px`,
          ...entrance({ frame, delay: stagger, duration: entranceFrames, style: entranceStyle, easing: animation.easing }),
        }}
      >
        <FittedText
          text={question.question}
          role="question"
          font="heading"
          maxWidth={questionWidth}
          maxHeight={Math.max(0, questionMaxHeight)}
          className="text-heading"
          style={{ textAlign: 'center', margin: '0 auto' }}
        />
      </div>

      <div className="options" style={{ gap: OPTION_GAP }}>
        {question.options.map((option, i) => (
          <div
            key={`${i}-${option}`}
            className="option"
            style={{
              padding: `${OPTION_PADDING_Y}px ${OPTION_PADDING_X}px`,
              gap: OPTION_MARKER_GAP,
              ...entrance({
                frame,
                delay: optionsStart + i * stagger,
                duration: entranceFrames,
                style: entranceStyle,
                easing: animation.easing,
              }),
            }}
          >
            <div
              className="option__marker"
              style={{ width: OPTION_MARKER_SIZE, height: OPTION_MARKER_SIZE, borderRadius: Math.min(radius, OPTION_MARKER_SIZE / 2) }}
            >
              {labels.optionMarkers[i] ?? String(i + 1)}
            </div>
            <FittedText
              text={option}
              role="option"
              font="heading"
              maxWidth={optionTextWidth}
              maxHeight={optionTextMaxHeight}
              ruleOverride={optionRuleOverride}
              className="option__text"
            />
          </div>
        ))}
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12 }}>
        <CountdownTimer startFrame={timerStartFrame} durationInFrames={timerDurationInFrames} size={timerSize} />
        {hint ? (
          <div
            className="timer__hint"
            style={{ height: HINT_HEIGHT, ...entrance({ frame, delay: timerStartFrame, duration: entranceFrames, style: 'fade', easing: animation.easing }) }}
          >
            {hint}
          </div>
        ) : null}
      </div>
    </SceneContainer>
  );
};

/**
 * Widescreen question layout. Same parts and timing as the portrait layout, budgeted per column:
 * left = question card (gets all the height the timer leaves) above the timer, right = options.
 */
const LandscapeQuestion: React.FC<QuestionScreenProps> = ({
  question,
  index,
  total,
  durationInFrames,
  transitionFrames,
  timerStartFrame,
  timerDurationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const themeContext = useQuizTheme();
  const { config, labels, entranceStyle, radius } = themeContext;
  const { animation, layout } = config;

  const metrics = getLayoutMetrics(config, true);
  const entranceFrames = animation.entranceSeconds * fps;
  const stagger = animation.staggerSeconds * fps;

  const columnGap = layout.gap * 2;
  const leftWidth = Math.round((metrics.contentWidth - columnGap) * 0.54);
  const rightWidth = metrics.contentWidth - columnGap - leftWidth;
  const rowHeight = metrics.contentHeight - HEADER_HEIGHT - layout.gap;

  const hint = labels.timerHint.trim();
  const questionWidth = cardTextWidth(leftWidth);
  // The column is narrower but taller than in portrait, so long questions may take more lines.
  const questionRule = config.typography.rules.question;
  const questionRuleOverride = useMemo(() => ({ maxLines: Math.max(questionRule.maxLines, 9) }), [questionRule.maxLines]);
  const questionChrome = layout.gap + CARD_PADDING_Y * 2 + CARD_BORDER * 2 + (hint ? HINT_HEIGHT + 12 : 0);
  // A long question takes height from the timer (down to 60% of its size), as in portrait.
  const baseTimer = Math.min(layout.timerSize, Math.round(rowHeight * 0.3));
  const questionNeed = measureFittedHeight(themeContext, {
    text: question.question,
    role: 'question',
    font: 'heading',
    maxWidth: questionWidth,
    ruleOverride: { maxSize: questionRule.minSize, maxLines: Number.MAX_SAFE_INTEGER },
  });
  const timerSize = Math.round(Math.max(baseTimer * 0.6, Math.min(baseTimer, rowHeight - questionChrome - questionNeed)));
  const questionMaxHeight = rowHeight - timerSize - questionChrome;

  const optionCount = question.options.length;
  const optionChrome = OPTION_PADDING_Y * 2 + CARD_BORDER * 2;
  const optionTextMaxHeight = Math.max(
    OPTION_MARKER_SIZE,
    Math.floor((rowHeight - OPTION_GAP * (optionCount - 1)) / optionCount) - optionChrome,
  );
  const optionTextWidth = getOptionTextWidth(rightWidth);
  const sharedOptionSize = Math.min(
    ...question.options.map(
      (option) =>
        measureFitted(themeContext, { text: option, role: 'option', font: 'heading', maxWidth: optionTextWidth, maxHeight: optionTextMaxHeight })
          .fontSize,
    ),
  );
  const optionRuleOverride = useMemo(() => ({ maxSize: sharedOptionSize }), [sharedOptionSize]);

  const timerProgress = progress(frame, timerStartFrame, timerDurationInFrames);
  const optionsStart = stagger * 3;
  const enter = (delay: number, style = entranceStyle) =>
    entrance({ frame, delay, duration: entranceFrames, style, easing: animation.easing });

  return (
    <SceneContainer durationInFrames={durationInFrames} transitionFrames={transitionFrames} showLogoOverlay>
      <div style={{ height: HEADER_HEIGHT, ...enter(0, 'fade') }}>
        <QuestionHeader index={index} total={total} progress={timerProgress} answered={false} width={metrics.contentWidth} />
      </div>

      <div style={{ display: 'flex', gap: columnGap, height: rowHeight, alignItems: 'center' }}>
        <div style={{ width: leftWidth, display: 'flex', flexDirection: 'column', alignItems: 'stretch', gap: layout.gap }}>
          <div className="card" style={{ padding: `${CARD_PADDING_Y}px ${CARD_PADDING_X}px`, ...enter(stagger) }}>
            <FittedText
              text={question.question}
              role="question"
              font="heading"
              maxWidth={questionWidth}
              maxHeight={Math.max(0, questionMaxHeight)}
              ruleOverride={questionRuleOverride}
              className="text-heading"
              style={{ textAlign: 'center', margin: '0 auto' }}
            />
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12 }}>
            <CountdownTimer startFrame={timerStartFrame} durationInFrames={timerDurationInFrames} size={timerSize} />
            {hint ? (
              <div className="timer__hint" style={{ height: HINT_HEIGHT, ...enter(timerStartFrame, 'fade') }}>
                {hint}
              </div>
            ) : null}
          </div>
        </div>

        <div className="options" style={{ width: rightWidth, gap: OPTION_GAP }}>
          {question.options.map((option, i) => (
            <div
              key={`${i}-${option}`}
              className="option"
              style={{ padding: `${OPTION_PADDING_Y}px ${OPTION_PADDING_X}px`, gap: OPTION_MARKER_GAP, ...enter(optionsStart + i * stagger) }}
            >
              <div
                className="option__marker"
                style={{ width: OPTION_MARKER_SIZE, height: OPTION_MARKER_SIZE, borderRadius: Math.min(radius, OPTION_MARKER_SIZE / 2) }}
              >
                {labels.optionMarkers[i] ?? String(i + 1)}
              </div>
              <FittedText
                text={option}
                role="option"
                font="heading"
                maxWidth={optionTextWidth}
                maxHeight={optionTextMaxHeight}
                ruleOverride={optionRuleOverride}
                className="option__text"
              />
            </div>
          ))}
        </div>
      </div>
    </SceneContainer>
  );
};
