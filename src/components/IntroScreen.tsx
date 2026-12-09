import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import type { QuizVideo } from '../types';
import { entrance } from '../utils/animation';
import { getLayoutMetrics } from '../utils/layout';
import { measureTextWidth } from '../utils/text';
import { FittedText, measureFittedHeight } from './FittedText';
import { HeroLogo } from './LogoOverlay';
import { SceneContainer } from './SceneContainer';
import { useQuizTheme } from './ThemeProvider';

/**
 * IntroScreen
 *
 * Hook screen: theme branding, category / difficulty chips, the hook (sized
 * to fit any length, animated word by word) and the optional sub-hook. Every
 * string comes from the quiz data or config labels.
 */
export interface IntroScreenProps {
  quiz: QuizVideo;
  durationInFrames: number;
  transitionFrames: number;
}

/** Chip geometry; mirrors the .chip / .chip-row rules in global.css. */
const CHIP_FONT_SIZE = 34;
const CHIP_LETTER_SPACING_EM = 0.08;
const CHIP_CHROME_X = 30 * 2 + 3 * 2;
const CHIP_HEIGHT = CHIP_FONT_SIZE + 14 * 2 + 3 * 2;
const CHIP_GAP = 18;

export const IntroScreen: React.FC<IntroScreenProps> = ({ quiz, durationInFrames, transitionFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const themeContext = useQuizTheme();
  const { config, labels, entranceStyle } = themeContext;
  const { animation, branding, layout } = config;

  const heroLogo = branding.showLogoOnIntro;
  const metrics = getLayoutMetrics(config, !heroLogo);
  const entranceFrames = animation.entranceSeconds * fps;
  const stagger = animation.staggerSeconds * fps;

  // Vertical budget: whatever the logo, chips and sub-hook don't use goes to the hook.
  const subHook = quiz.intro.subHook?.trim();
  const subHookHeight = subHook
    ? measureFittedHeight(themeContext, { text: subHook, role: 'subHook', font: 'body', maxWidth: metrics.contentWidth })
    : 0;
  const difficulty = [labels.difficultyPrefix, quiz.difficulty].filter(Boolean).join(' ');
  const chipWidths = [quiz.category, difficulty].map(
    (text) =>
      measureTextWidth(text, themeContext.fonts.heading, themeContext.fonts.headingWeight, CHIP_FONT_SIZE, CHIP_LETTER_SPACING_EM, true) +
      CHIP_CHROME_X,
  );
  const chipRows = chipWidths[0] + CHIP_GAP + chipWidths[1] > metrics.contentWidth ? 2 : 1;
  const chipRowHeight = chipRows * CHIP_HEIGHT + (chipRows - 1) * CHIP_GAP;
  const sections = 2 + (heroLogo ? 1 : 0) + (subHook ? 1 : 0);
  const hookMaxHeight =
    metrics.contentHeight -
    (heroLogo ? layout.heroLogoHeight : 0) -
    chipRowHeight -
    subHookHeight -
    layout.gap * (sections - 1);

  const hookWords = quiz.intro.hook.trim().split(/\s+/);
  const hookStart = stagger * 2;
  // Long hooks speed up their word-by-word reveal so the full hook is always
  // readable well before the scene ends (all words in within ~35% of the intro).
  const wordStagger = Math.min(stagger, (durationInFrames * 0.35) / Math.max(1, hookWords.length));
  const subHookStart = hookStart + wordStagger * hookWords.length + entranceFrames * 0.5;

  return (
    <SceneContainer
      durationInFrames={durationInFrames}
      transitionFrames={transitionFrames}
      showLogoOverlay={!heroLogo}
      centered
    >
      {heroLogo ? (
        <div style={entrance({ frame, delay: 0, duration: entranceFrames, style: 'scale', easing: 'back-out' })}>
          <HeroLogo />
        </div>
      ) : null}

      <div
        className="chip-row"
        style={entrance({ frame, delay: stagger, duration: entranceFrames, style: entranceStyle, easing: animation.easing })}
      >
        <span className="chip">{quiz.category}</span>
        <span className="chip chip--accent">{difficulty}</span>
      </div>

      <FittedText
        text={quiz.intro.hook}
        role="hook"
        font="heading"
        maxWidth={metrics.contentWidth}
        maxHeight={hookMaxHeight}
        className="text-heading text-shadow"
        renderWords={(words) =>
          words.map((word, i) => (
            <React.Fragment key={i}>
              <span
                style={{
                  display: 'inline-block',
                  ...entrance({
                    frame,
                    delay: hookStart + i * wordStagger,
                    duration: entranceFrames,
                    style: entranceStyle,
                    easing: animation.easing,
                  }),
                }}
              >
                {word}
              </span>{' '}
            </React.Fragment>
          ))
        }
      />

      {subHook ? (
        <FittedText
          text={subHook}
          role="subHook"
          font="body"
          maxWidth={metrics.contentWidth}
          className="accent-text"
          style={entrance({ frame, delay: subHookStart, duration: entranceFrames, style: 'fade', easing: animation.easing })}
        />
      ) : null}
    </SceneContainer>
  );
};
