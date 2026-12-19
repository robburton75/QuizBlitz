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

/**
 * Widescreen frames (e.g. 1920x1080) put the tick, label and answer in a left column and the explanation and
 * fun fact in a right column; portrait frames stack everything.
 */
export const AnswerReveal: React.FC<AnswerRevealProps> = (props) => {
  const { config } = useQuizTheme();
  return config.video.width > config.video.height ? <LandscapeAnswer {...props} /> : <PortraitAnswer {...props} />;
};

/** Circle pops in, tick draws itself. */
const SuccessIcon: React.FC<{ size: number; entranceFrames: number }> = ({ size, entranceFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { theme } = useQuizTheme();
  const iconProgress = progress(frame, 0, entranceFrames * 1.4, 'back-out');
  const checkDraw = progress(frame, entranceFrames * 0.4, entranceFrames, 'ease-out');
  const glow = interpolate(Math.sin((frame / fps) * Math.PI * 2), [-1, 1], [0.35, 0.8]);
  const checkLength = size * 0.75;
  return (
    <svg
      width={size}
      height={size}
      viewBox={`0 0 ${size} ${size}`}
      style={{ transform: `scale(${iconProgress})`, filter: `drop-shadow(0 0 ${30 * glow}px ${theme.colors.success})`, flex: '0 0 auto' }}
    >
      <circle cx={size / 2} cy={size / 2} r={size / 2 - 6} fill={theme.colors.success} />
      <path
        d={`M ${size * 0.28} ${size * 0.52} L ${size * 0.44} ${size * 0.67} L ${size * 0.73} ${size * 0.36}`}
        fill="none"
        stroke={theme.colors.background}
        strokeWidth={size * 0.09}
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray={checkLength}
        strokeDashoffset={checkLength * (1 - checkDraw)}
      />
    </svg>
  );
};

const PortraitAnswer: React.FC<AnswerRevealProps> = ({ question, index, total, durationInFrames, transitionFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const themeContext = useQuizTheme();
  const { theme, config, labels } = themeContext;
  const { animation, layout } = config;
  const revealStyle = theme.animation.answerRevealStyle;

  const metrics = getLayoutMetrics(config, true);
  const entranceFrames = animation.entranceSeconds * fps;
  const stagger = Math.max(animation.staggerSeconds * fps * 2, 4);
  const bodyWidth = metrics.contentWidth;
  const iconSize = layout.successIconSize;
  const cardTextWidth = getCardTextWidth(bodyWidth);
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
    iconSize -
    labelHeight -
    (answerHeight + CARD_PADDING_Y * 2 + CARD_BORDER * 2) -
    layout.gap * (sections - 1);
  const explanationMax = explanation ? (funFact ? remaining * 0.5 : remaining) : 0;
  const funFactShare = explanation ? remaining * 0.5 : remaining;
  const funFactMax = funFact ? funFactShare - CARD_PADDING_Y * 2 - CARD_BORDER * 2 - FUN_FACT_LABEL_HEIGHT : 0;

  // ---- Animation -------------------------------------------------------------
  const reveal = (step: number) =>
    entrance({ frame, delay: step * stagger, duration: entranceFrames, style: revealStyle, easing: animation.easing });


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

      <SuccessIcon size={iconSize} entranceFrames={entranceFrames} />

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
        style={{ width: bodyWidth, padding: `${CARD_PADDING_Y}px ${CARD_PADDING_X}px`, ...reveal(2) }}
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
          maxWidth={bodyWidth}
          maxHeight={Math.max(0, explanationMax)}
          className="text-body"
          style={reveal(3)}
        />
      ) : null}

      {funFact ? (
        <div className="card fun-fact" style={{ width: bodyWidth, padding: `${CARD_PADDING_Y}px ${CARD_PADDING_X}px`, ...reveal(4) }}>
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

const LandscapeAnswer: React.FC<AnswerRevealProps> = ({ question, index, total, durationInFrames, transitionFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const themeContext = useQuizTheme();
  const { theme, config, labels } = themeContext;
  const { animation, layout } = config;
  const revealStyle = theme.animation.answerRevealStyle;

  const metrics = getLayoutMetrics(config, true);
  const entranceFrames = animation.entranceSeconds * fps;
  const stagger = Math.max(animation.staggerSeconds * fps * 2, 4);
  const reveal = (step: number) =>
    entrance({ frame, delay: step * stagger, duration: entranceFrames, style: revealStyle, easing: animation.easing });
  const labelHeight = Math.ceil(config.typography.rules.label.maxSize * config.typography.rules.label.lineHeight);

  const funFact = question.funFact?.trim();
  const explanation = question.explanation?.trim();
  const twoColumns = Boolean(funFact || explanation);
  const columnGap = layout.gap * 2;
  const rowHeight = metrics.contentHeight - HEADER_HEIGHT - layout.gap;
  // Without an explanation or fun fact the answer gets a centred column of two thirds of the frame.
  const leftWidth = twoColumns ? Math.round((metrics.contentWidth - columnGap) * 0.5) : Math.min(metrics.contentWidth, Math.round(metrics.width * 0.66));
  const rightWidth = metrics.contentWidth - columnGap - leftWidth;
  const iconSize = Math.min(layout.successIconSize, Math.round(rowHeight * 0.2));
  const answerMaxHeight = Math.min(ANSWER_MAX_HEIGHT, rowHeight - iconSize - labelHeight - layout.gap * 2 - CARD_PADDING_Y * 2 - CARD_BORDER * 2);

  // Right column: explanation and fun fact share the height.
  const cardChrome = CARD_PADDING_Y * 2 + CARD_BORDER * 2;
  const funFactTextWidth = getCardTextWidth(rightWidth);
  const funFactNeed = funFact
    ? measureFittedHeight(themeContext, { text: funFact, role: 'funFact', font: 'body', maxWidth: funFactTextWidth, maxHeight: rowHeight }) +
      cardChrome + FUN_FACT_LABEL_HEIGHT
    : 0;
  const explanationMax = explanation ? rowHeight - (funFact ? Math.min(funFactNeed, rowHeight * 0.55) + layout.gap : 0) : 0;
  const funFactMax = funFact ? rowHeight - (explanation ? Math.min(explanationMax, rowHeight * 0.45) + layout.gap : 0) - cardChrome - FUN_FACT_LABEL_HEIGHT : 0;

  return (
    <SceneContainer durationInFrames={durationInFrames} transitionFrames={transitionFrames} showLogoOverlay>
      <div style={{ height: HEADER_HEIGHT }}>
        <QuestionHeader index={index} total={total} progress={progress(frame, 0, entranceFrames, 'ease-out')} answered width={metrics.contentWidth} />
      </div>

      <div style={{ display: 'flex', gap: columnGap, height: rowHeight, alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ width: leftWidth, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: layout.gap, textAlign: 'center' }}>
          <SuccessIcon size={iconSize} entranceFrames={entranceFrames} />
          <FittedText
            text={labels.correctAnswer}
            role="label"
            font="heading"
            uppercase
            letterSpacingEm={0.14}
            maxWidth={leftWidth}
            className="reveal-label"
            style={reveal(1)}
          />
          <div className="card answer-card" style={{ width: leftWidth, padding: `${CARD_PADDING_Y}px ${CARD_PADDING_X}px`, ...reveal(2) }}>
            <FittedText
              text={question.correctAnswer}
              role="answer"
              font="heading"
              maxWidth={getCardTextWidth(leftWidth)}
              maxHeight={Math.max(0, answerMaxHeight)}
              className="text-heading"
              style={{ margin: '0 auto' }}
            />
          </div>
        </div>

        {twoColumns ? (
          <div style={{ width: rightWidth, display: 'flex', flexDirection: 'column', gap: layout.gap }}>
            {explanation ? (
              <FittedText
                text={explanation}
                role="explanation"
                font="body"
                maxWidth={rightWidth}
                maxHeight={Math.max(0, explanationMax)}
                className="text-body"
                style={reveal(3)}
              />
            ) : null}
            {funFact ? (
              <div className="card fun-fact" style={{ width: rightWidth, padding: `${CARD_PADDING_Y}px ${CARD_PADDING_X}px`, ...reveal(4) }}>
                <div className="fun-fact__label" style={{ fontSize: config.typography.rules.label.maxSize }}>
                  {labels.funFact}
                </div>
                <FittedText
                  text={funFact}
                  role="funFact"
                  font="body"
                  maxWidth={funFactTextWidth}
                  maxHeight={Math.max(0, funFactMax)}
                  className="text-body"
                  style={{ color: theme.colors.textPrimary }}
                />
              </div>
            ) : null}
          </div>
        ) : null}
      </div>
    </SceneContainer>
  );
};
