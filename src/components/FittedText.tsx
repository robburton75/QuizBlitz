import React, { useMemo, type CSSProperties } from 'react';
import type { FontSizeRule, TextRole } from '../types';
import { fitText } from '../utils/text';
import { useQuizTheme, type QuizThemeContextValue } from './ThemeProvider';

/**
 * FittedText
 *
 * Renders a block of text at the largest font size that fits the given box,
 * within the min/max/maxLines rule configured for its `role` in
 * config.typography.rules. Long questions shrink, short hooks grow, and the
 * text can never overflow its box.
 */
export interface FittedTextProps {
  text: string;
  role: TextRole;
  /** Which theme font to use. */
  font: 'heading' | 'body';
  /** Available width in px. */
  maxWidth: number;
  /** Available height in px (optional). */
  maxHeight?: number;
  /** Font weight override (defaults to the theme weight for the chosen font). */
  weight?: number;
  uppercase?: boolean;
  /** Letter spacing in em; also applied to measurement. */
  letterSpacingEm?: number;
  className?: string;
  style?: CSSProperties;
  /** Optional custom renderer for the words (e.g. staggered word animation). */
  renderWords?: (words: string[]) => React.ReactNode;
  /** Override parts of the configured rule, e.g. cap maxSize to match sibling elements. */
  ruleOverride?: Partial<FontSizeRule>;
}

export const FittedText: React.FC<FittedTextProps> = ({
  text,
  role,
  font,
  maxWidth,
  maxHeight,
  weight,
  uppercase = false,
  letterSpacingEm = 0,
  className,
  style,
  renderWords,
  ruleOverride,
}) => {
  const { config, fonts } = useQuizTheme();
  const baseRule = config.typography.rules[role];
  const rule = useMemo(() => ({ ...baseRule, ...ruleOverride }), [baseRule, ruleOverride]);
  const fontFamily = font === 'heading' ? fonts.heading : fonts.body;
  const fontWeight = weight ?? (font === 'heading' ? fonts.headingWeight : fonts.bodyWeight);

  const fit = useMemo(
    () => fitText({ text, fontFamily, fontWeight, maxWidth, maxHeight, rule, letterSpacingEm, uppercase }),
    [text, fontFamily, fontWeight, maxWidth, maxHeight, rule, letterSpacingEm, uppercase],
  );

  // Lines that fit: normally rule.maxLines, more if the height budget allows (see fitText).
  const allowedLines = Math.max(rule.maxLines, fit.clamped ? 0 : fit.lineCount);
  const lineClamp = Math.max(
    1,
    maxHeight !== undefined ? Math.min(allowedLines, Math.floor(maxHeight / (fit.fontSize * rule.lineHeight))) : allowedLines,
  );

  return (
    <p
      className={`fitted-text ${className ?? ''}`}
      style={{
        fontFamily,
        fontWeight,
        fontSize: fit.fontSize,
        lineHeight: rule.lineHeight,
        letterSpacing: letterSpacingEm ? `${letterSpacingEm}em` : undefined,
        textTransform: uppercase ? 'uppercase' : undefined,
        WebkitLineClamp: lineClamp,
        maxWidth,
        ...style,
      }}
    >
      {renderWords ? renderWords(text.trim().split(/\s+/)) : text}
    </p>
  );
};

export interface FittedMeasurement {
  fontSize: number;
  /** Rendered block height in px. */
  height: number;
}

/**
 * Measures how a FittedText block will be laid out. Plain function (not a
 * hook) so it can be called in loops when budgeting vertical space.
 */
export const measureFitted = (
  themeContext: QuizThemeContextValue,
  options: Omit<FittedTextProps, 'className' | 'style' | 'renderWords'>,
): FittedMeasurement => {
  const { config, fonts } = themeContext;
  const rule = { ...config.typography.rules[options.role], ...options.ruleOverride };
  const fontFamily = options.font === 'heading' ? fonts.heading : fonts.body;
  const fontWeight = options.weight ?? (options.font === 'heading' ? fonts.headingWeight : fonts.bodyWeight);
  const fit = fitText({
    text: options.text,
    fontFamily,
    fontWeight,
    maxWidth: options.maxWidth,
    maxHeight: options.maxHeight,
    rule,
    letterSpacingEm: options.letterSpacingEm,
    uppercase: options.uppercase,
  });
  const lines = fit.clamped ? rule.maxLines : fit.lineCount;
  const height = lines * fit.fontSize * rule.lineHeight;
  return {
    fontSize: fit.fontSize,
    height: Math.ceil(options.maxHeight !== undefined ? Math.min(height, options.maxHeight) : height),
  };
};

/** Height in px that a FittedText block will occupy. */
export const measureFittedHeight = (
  themeContext: QuizThemeContextValue,
  options: Omit<FittedTextProps, 'className' | 'style' | 'renderWords'>,
): number => measureFitted(themeContext, options).height;
