import React, { createContext, useContext, useEffect, useMemo, useState, type CSSProperties } from 'react';
import { AbsoluteFill, cancelRender, continueRender, delayRender } from 'remotion';
import type { AnswerRevealStyle, LabelConfig, Theme, VideoConfig } from '../types';
import { loadFonts } from '../utils/fonts';
import { fontStack } from '../utils/text';

/**
 * ThemeProvider
 *
 * Makes the active theme, the global config and the resolved labels available
 * to every component via `useQuizTheme()`, and exposes all theme colours as
 * CSS custom properties (e.g. `var(--color-primary)`) so the stylesheet never
 * contains a colour value. It also blocks rendering (delayRender) until the
 * theme's fonts are loaded, so auto-fitted text is measured with real metrics.
 */

export interface ResolvedFonts {
  /** CSS font-family value for headings. */
  heading: string;
  /** CSS font-family value for body copy. */
  body: string;
  headingWeight: number;
  bodyWeight: number;
}

export interface QuizThemeContextValue {
  theme: Theme;
  config: VideoConfig;
  labels: LabelConfig;
  fonts: ResolvedFonts;
  /** Card / button corner radius in px. */
  radius: number;
  /** Entrance style for non-reveal elements. */
  entranceStyle: AnswerRevealStyle;
  /** Colour used by the countdown in its final seconds. */
  dangerColor: string;
}

const QuizThemeContext = createContext<QuizThemeContextValue | null>(null);

/** Access the active theme context. Throws if used outside a ThemeProvider. */
export const useQuizTheme = (): QuizThemeContextValue => {
  const value = useContext(QuizThemeContext);
  if (!value) {
    throw new Error('useQuizTheme() must be used inside <ThemeProvider>.');
  }
  return value;
};

export interface ThemeProviderProps {
  theme: Theme;
  config: VideoConfig;
  labels: LabelConfig;
  children: React.ReactNode;
}

export const ThemeProvider: React.FC<ThemeProviderProps> = ({ theme, config, labels, children }) => {
  const [fontsReady, setFontsReady] = useState(false);
  // Block the very first frame synchronously, before any effect has run.
  const [initialHandle] = useState(() => delayRender(`Loading fonts for theme "${theme.name}"`));

  useEffect(() => {
    let active = true;
    let released = false;
    // A fresh handle per theme, so switching themes in the Studio also waits for fonts.
    const handle = delayRender(`Loading fonts for theme "${theme.name}"`);
    const release = () => {
      if (!released) {
        released = true;
        continueRender(handle);
      }
    };
    continueRender(initialHandle);
    setFontsReady(false);
    loadFonts(theme.fonts.sources)
      .then(() => {
        if (active) {
          setFontsReady(true);
        }
        release();
      })
      .catch((err: unknown) => cancelRender(err instanceof Error ? err : new Error(String(err))));
    return () => {
      active = false;
      release();
    };
  }, [theme, initialHandle]);

  const value = useMemo<QuizThemeContextValue>(
    () => ({
      theme,
      config,
      labels,
      fonts: {
        heading: fontStack(theme.fonts.heading, config.typography.fallbackFontStack),
        body: fontStack(theme.fonts.body, config.typography.fallbackFontStack),
        headingWeight: theme.fonts.headingWeight ?? 800,
        bodyWeight: theme.fonts.bodyWeight ?? 400,
      },
      radius: theme.shape?.cornerRadius ?? config.layout.cornerRadius,
      entranceStyle: theme.animation.entranceStyle ?? theme.animation.answerRevealStyle,
      dangerColor: theme.colors.danger ?? theme.colors.accent,
    }),
    [theme, config, labels],
  );

  const cssVariables = useMemo(
    () =>
      ({
        '--color-primary': theme.colors.primary,
        '--color-secondary': theme.colors.secondary,
        '--color-accent': theme.colors.accent,
        '--color-success': theme.colors.success,
        '--color-background': theme.colors.background,
        '--color-surface': theme.colors.surface,
        '--color-text-primary': theme.colors.textPrimary,
        '--color-text-secondary': theme.colors.textSecondary,
        '--color-danger': value.dangerColor,
        '--font-heading': value.fonts.heading,
        '--font-body': value.fonts.body,
        '--weight-heading': value.fonts.headingWeight,
        '--weight-body': value.fonts.bodyWeight,
        '--radius': `${value.radius}px`,
        '--gap': `${config.layout.gap}px`,
        '--safe-top': `${config.layout.safeArea.top}px`,
        '--safe-right': `${config.layout.safeArea.right}px`,
        '--safe-bottom': `${config.layout.safeArea.bottom}px`,
        '--safe-left': `${config.layout.safeArea.left}px`,
      }) as CSSProperties,
    [theme, config, value],
  );

  return (
    <QuizThemeContext.Provider value={value}>
      <AbsoluteFill className="quiz-root" style={cssVariables}>
        {fontsReady ? children : null}
      </AbsoluteFill>
    </QuizThemeContext.Provider>
  );
};
