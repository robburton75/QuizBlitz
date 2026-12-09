import React from 'react';
import { interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import type { QuizQuestion } from '../types';
import { entrance, progress } from '../utils/animation';
import { CARD_BORDER, CARD_PADDING_X, CARD_PADDING_Y, cardTextWidth as getCardTextWidth, getLayoutMetrics, HEADER_HEIGHT } from '../utils/layout';
import { FittedText, measureFittedHeight } from './FittedText';
import { QuestionHeader } from './QuestionHeader';
import { SceneContainer } from './SceneContainer';
import { useQuizTheme } from './ThemeProvider';

/**
 * AnswerReveal
 *
 * Shows the correct answer with an animated success indicator, the
 * explanation and the optional fun fact. Elements enter in sequence using
 * the theme's answerRevealStyle ("fade" | "slide" | "scale").
 */
export interface AnswerRevealProps {
  question: QuizQuestion;
  index: number;
  total: number;
  durationInFrames: number;
  transitionFrames: number;
}

const ANSWER_MAX_HEIGHT = 300;
const FUN_FACT_LABEL_HEIGHT = 52;

export const AnswerReveal: React.FC<AnswerRevealProps> = ({ question, index, total, durationInFrames, transitionFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const themeContext = useQuizTheme();
  const { theme, config, labels } = themeContext;
  const { animation, layout } = config;
  const revealStyle = theme.animation.answerRevealStyle;

  const metrics = getLayoutMetrics(config, true);
  const entranceFrames = animation.entranceSeconds * fps;
  const stagger = Math.max(animation.staggerSeconds * fps * 2, 4);
  const cardTextWidth = getCardTextWidth(metrics.contentWidth);
  const labelHeight = Math.ceil(config.typography.rules.label.maxSize * config.typography.rules.label.lineHeight);

  // ---- Vertical budget -------------------------------------------------------
  const funFact = question.funFact?.trim();
  const explanation = question.explanation?.trim();
  const answerHeight = measureFittedHeight(themeContext, {
    text: question.correctAnswer,
    role: 'answer',
    font: 'heading',
    maxWidth: cardTextWidth,
    maxHeight: ANSWER_MAX_HEIGHT,
  });
  const sections = 4 + (explanation ? 1 : 0) + (funFact ? 1 : 0);
  const remaining =
    metrics.contentHeight -
    HEADER_HEIGHT -
    layout.successIconSize -
    labelHeight -
    (answerHeight + CARD_PADDING_Y * 2 + CARD_BORDER * 2) -
    layout.gap * (sections - 1);
  const explanationMax = explanation ? (funFact ? remaining * 0.5 : remaining) : 0;
  const funFactShare = explanation ? remaining * 0.5 : remaining;
  const funFactMax = funFact ? funFactShare - CARD_PADDING_Y * 2 - CARD_BORDER * 2 - FUN_FACT_LABEL_HEIGHT : 0;

  // ---- Animation -------------------------------------------------------------
  const iconProgress = progress(frame, 0, entranceFrames * 1.4, 'back-out');
  const checkDraw = progress(frame, entranceFrames * 0.4, entranceFrames, 'ease-out');
  const reveal = (step: number) =>
    entrance({ frame, delay: step * stagger, duration: entranceFrames, style: revealStyle, easing: animation.easing });
  const glow = interpolate(Math.sin((frame / fps) * Math.PI * 2), [-1, 1], [0.35, 0.8]);

  const iconSize = layout.successIconSize;
  const checkLength = iconSize * 0.75;

  return (
    <SceneContainer durationInFrames={durationInFrames} transitionFrames={transitionFrames} showLogoOverlay centered>
      <div style={{ height: HEADER_HEIGHT, width: '100%', textAlign: 'left' }}>
        <QuestionHeader
          index={index}
          total={total}
          progress={progress(frame, 0, entranceFrames, 'ease-out')}
          answered
          width={metrics.contentWidth}
        />
      </div>

      {/* Success indicator: circle pops in, tick draws itself. */}
      <svg
        width={iconSize}
        height={iconSize}
        viewBox={`0 0 ${iconSize} ${iconSize}`}
        style={{
          transform: `scale(${iconProgress})`,
          filter: `drop-shadow(0 0 ${30 * glow}px ${theme.colors.success})`,
          flex: '0 0 auto',
        }}
      >
        <circle cx={iconSize / 2} cy={iconSize / 2} r={iconSize / 2 - 6} fill={theme.colors.success} />
        <path
          d={`M ${iconSize * 0.28} ${iconSize * 0.52} L ${iconSize * 0.44} ${iconSize * 0.67} L ${iconSize * 0.73} ${iconSize * 0.36}`}
          fill="none"
          stroke={theme.colors.background}
          strokeWidth={iconSize * 0.09}
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeDasharray={checkLength}
          strokeDashoffset={checkLength * (1 - checkDraw)}
        />
      </svg>

      <FittedText
        text={labels.correctAnswer}
        role="label"
        font="heading"
        uppercase
        letterSpacingEm={0.14}
        maxWidth={metrics.contentWidth}
        className="reveal-label"
        style={reveal(1)}
      />

      <div
        className="card answer-card"
        style={{ width: '100%', padding: `${CARD_PADDING_Y}px ${CARD_PADDING_X}px`, ...reveal(2) }}
      >
        <FittedText
          text={question.correctAnswer}
          role="answer"
          font="heading"
          maxWidth={cardTextWidth}
          maxHeight={ANSWER_MAX_HEIGHT}
          className="text-heading"
          style={{ margin: '0 auto' }}
        />
      </div>

      {explanation ? (
        <FittedText
          text={explanation}
          role="explanation"
          font="body"
          maxWidth={metrics.contentWidth}
          maxHeight={Math.max(0, explanationMax)}
          className="text-body"
          style={reveal(3)}
        />
      ) : null}

      {funFact ? (
        <div className="card fun-fact" style={{ width: '100%', padding: `${CARD_PADDING_Y}px ${CARD_PADDING_X}px`, ...reveal(4) }}>
          <div className="fun-fact__label" style={{ fontSize: config.typography.rules.label.maxSize }}>
            {labels.funFact}
          </div>
          <FittedText
            text={funFact}
            role="funFact"
            font="body"
            maxWidth={cardTextWidth}
            maxHeight={Math.max(0, funFactMax)}
            className="text-body"
            style={{ margin: '0 auto', color: theme.colors.textPrimary }}
          />
        </div>
      ) : null}
    </SceneContainer>
  );
};
