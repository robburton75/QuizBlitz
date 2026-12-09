import type { FontSizeRule } from '../types';

/**
 * Text utilities: template filling, font stacks and automatic text fitting.
 */

/** Replaces `{name}` placeholders, e.g. fillTemplate("Question {current}", {current: 1}). */
export const fillTemplate = (template: string, values: Record<string, string | number>): string =>
  template.replace(/\{(\w+)\}/g, (match, key: string) => (key in values ? String(values[key]) : match));

/** Builds a CSS font-family value: the theme family followed by the configured fallback stack. */
export const fontStack = (family: string, fallback: string): string => {
  const quoted = /^["'].*["']$/.test(family) ? family : `"${family}"`;
  return fallback ? `${quoted}, ${fallback}` : quoted;
};

export interface FitTextOptions {
  text: string;
  /** Full CSS font-family value (use `fontStack`). */
  fontFamily: string;
  fontWeight: number | string;
  /** Available width in px. */
  maxWidth: number;
  /** Available height in px (optional: if omitted only `maxLines` limits the size). */
  maxHeight?: number;
  rule: FontSizeRule;
  /** Extra letter spacing in em (matches the CSS letter-spacing applied). */
  letterSpacingEm?: number;
  /** Apply when the text will be rendered in uppercase. */
  uppercase?: boolean;
}

export interface FitTextResult {
  fontSize: number;
  lineCount: number;
  /** True when even the minimum size could not satisfy the constraints. */
  clamped: boolean;
}

let measureContext: CanvasRenderingContext2D | null = null;
const getContext = (): CanvasRenderingContext2D | null => {
  if (measureContext) {
    return measureContext;
  }
  if (typeof document === 'undefined') {
    return null;
  }
  measureContext = document.createElement('canvas').getContext('2d');
  return measureContext;
};

const cache = new Map<string, FitTextResult>();

/**
 * Greedy word-wrap: returns the number of lines `words` occupy at the current
 * context font, or Infinity if a single word is wider than the box (which
 * means the font is too big, since we never break inside words).
 */
const countLines = (
  ctx: CanvasRenderingContext2D,
  words: string[],
  maxWidth: number,
  fontSize: number,
  letterSpacingEm: number,
  allowWordBreaks = false,
): number => {
  const measure = (s: string) => ctx.measureText(s).width + s.length * letterSpacingEm * fontSize;
  let lines = 1;
  let current = '';
  for (const word of words) {
    const wordWidth = measure(word);
    if (wordWidth > maxWidth) {
      if (!allowWordBreaks) {
        return Number.POSITIVE_INFINITY;
      }
      // Mirrors CSS `overflow-wrap: break-word`: the word starts a new line and
      // is split across as many lines as it needs.
      const pieces = Math.ceil(wordWidth / maxWidth);
      lines += (current ? 1 : 0) + pieces - 1;
      current = '';
      continue;
    }
    const candidate = current ? `${current} ${word}` : word;
    if (measure(candidate) <= maxWidth) {
      current = candidate;
    } else {
      lines += 1;
      current = word;
    }
  }
  return lines;
};

/**
 * Finds the largest font size (within the rule's min/max) at which `text`
 * wraps into at most `rule.maxLines` lines and fits `maxHeight`.
 *
 * Uses canvas text metrics with the real (already loaded) font, so it is
 * deterministic across frames and machines. Results are memoised.
 * If nothing fits, the minimum size is returned with `clamped: true`; the
 * CSS in components additionally line-clamps so text can never overflow.
 */
export const fitText = (options: FitTextOptions): FitTextResult => {
  const { text, fontFamily, fontWeight, maxWidth, maxHeight, rule, letterSpacingEm = 0, uppercase = false } = options;
  const key = JSON.stringify([text, fontFamily, fontWeight, maxWidth, maxHeight, rule, letterSpacingEm, uppercase]);
  const cached = cache.get(key);
  if (cached) {
    return cached;
  }

  const ctx = getContext();
  const content = (uppercase ? text.toUpperCase() : text).trim();
  if (!ctx || content.length === 0) {
    return { fontSize: rule.maxSize, lineCount: 1, clamped: false };
  }
  const words = content.split(/\s+/);
  // Small safety margin so sub-pixel differences between canvas metrics and
  // DOM layout can never push a word onto an unexpected extra line.
  const usableWidth = maxWidth * 0.985 - 2;

  const fits = (size: number): number | null => {
    ctx.font = `${fontWeight} ${size}px ${fontFamily}`;
    const lines = countLines(ctx, words, usableWidth, size, letterSpacingEm);
    if (lines > rule.maxLines) {
      return null;
    }
    if (maxHeight !== undefined && lines * size * rule.lineHeight > maxHeight) {
      return null;
    }
    return lines;
  };

  // Binary search over integer pixel sizes.
  let low = Math.floor(rule.minSize);
  let high = Math.ceil(rule.maxSize);
  let best: FitTextResult | null = null;
  while (low <= high) {
    const mid = Math.floor((low + high) / 2);
    const lines = fits(mid);
    if (lines !== null) {
      best = { fontSize: mid, lineCount: lines, clamped: false };
      low = mid + 1;
    } else {
      high = mid - 1;
    }
  }

  // Fallback 1: too long for maxLines even at the minimum size. If a height
  // budget exists, allow extra lines as long as they still fit inside it.
  if (!best && maxHeight !== undefined) {
    for (let size = Math.floor(rule.maxSize); size >= rule.minSize; size--) {
      ctx.font = `${fontWeight} ${size}px ${fontFamily}`;
      const lines = countLines(ctx, words, usableWidth, size, letterSpacingEm);
      if (Number.isFinite(lines) && lines * size * rule.lineHeight <= maxHeight) {
        best = { fontSize: size, lineCount: lines, clamped: false };
        break;
      }
    }
  }

  // Fallback 2: a single word is wider than the box even at the minimum size.
  // Accept breaking inside words (as CSS will) if the result fits.
  if (!best) {
    ctx.font = `${fontWeight} ${rule.minSize}px ${fontFamily}`;
    const lines = countLines(ctx, words, usableWidth, rule.minSize, letterSpacingEm, true);
    const heightOk = maxHeight === undefined || lines * rule.minSize * rule.lineHeight <= maxHeight;
    if (lines <= rule.maxLines && heightOk) {
      best = { fontSize: rule.minSize, lineCount: lines, clamped: false };
    }
  }

  if (!best) {
    ctx.font = `${fontWeight} ${rule.minSize}px ${fontFamily}`;
    const lines = countLines(ctx, words, usableWidth, rule.minSize, letterSpacingEm, true);
    best = { fontSize: rule.minSize, lineCount: Number.isFinite(lines) ? lines : rule.maxLines, clamped: true };
  }
  cache.set(key, best);
  return best;
};

/** Width in px of a single line of text in the given font (0 outside a browser). */
export const measureTextWidth = (
  text: string,
  fontFamily: string,
  fontWeight: number | string,
  fontSize: number,
  letterSpacingEm = 0,
  uppercase = false,
): number => {
  const ctx = getContext();
  if (!ctx) {
    return 0;
  }
  const content = uppercase ? text.toUpperCase() : text;
  ctx.font = `${fontWeight} ${fontSize}px ${fontFamily}`;
  return ctx.measureText(content).width + content.length * letterSpacingEm * fontSize;
};
