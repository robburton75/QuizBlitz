import type { CSSProperties } from 'react';
import { Easing, interpolate } from 'remotion';
import type { AnswerRevealStyle, EasingName, SceneTransition } from '../types';

/**
 * Animation helpers built on Remotion's `interpolate`.
 *
 * Every function is pure (frame in, style out), which keeps renders
 * deterministic and lets components stay free of timing logic.
 */

const EASING_FUNCTIONS: Record<EasingName, (t: number) => number> = {
  linear: Easing.linear,
  ease: Easing.ease,
  'ease-in': Easing.in(Easing.cubic),
  'ease-out': Easing.out(Easing.cubic),
  'ease-in-out': Easing.inOut(Easing.cubic),
  'back-out': Easing.out(Easing.back(1.6)),
  bounce: Easing.bounce,
};

/** Maps a configured easing name to a Remotion easing function. */
export const getEasing = (name: EasingName): ((t: number) => number) => EASING_FUNCTIONS[name] ?? Easing.linear;

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

/** 0 -> 1 progress between `start` and `start + duration` frames. */
export const progress = (frame: number, start: number, duration: number, easing: EasingName = 'linear'): number =>
  interpolate(frame, [start, start + Math.max(1, duration)], [0, 1], { ...clamp, easing: getEasing(easing) });

/** Fade transition: opacity 0 -> 1. */
export const fade = (p: number): CSSProperties => ({ opacity: p });

/** Slide transition: moves in from `distance` px along the given axis while fading. */
export const slide = (p: number, distance = 120, axis: 'x' | 'y' = 'y'): CSSProperties => ({
  opacity: interpolate(p, [0, 0.6], [0, 1], clamp),
  transform: axis === 'x' ? `translateX(${(1 - p) * distance}px)` : `translateY(${(1 - p) * distance}px)`,
});

/** Scale transition: grows from `from` to 1 while fading. */
export const scale = (p: number, from = 0.6): CSSProperties => ({
  opacity: interpolate(p, [0, 0.5], [0, 1], clamp),
  transform: `scale(${from + (1 - from) * p})`,
});

/** Applies the theme-selected style ("fade" | "slide" | "scale") for a progress value. */
export const styleForReveal = (style: AnswerRevealStyle, p: number): CSSProperties => {
  // Once an entrance has finished, emit no transform/opacity at all. Leaving
  // identity transforms on many elements makes Chrome promote them to
  // compositor layers, which can drop card backgrounds from captured frames.
  if (p >= 1) {
    return {};
  }
  switch (style) {
    case 'slide':
      return slide(p);
    case 'scale':
      return scale(p);
    case 'fade':
    default:
      return fade(p);
  }
};

export interface EntranceOptions {
  frame: number;
  /** Frame at which the element starts animating. */
  delay: number;
  duration: number;
  style: AnswerRevealStyle;
  easing: EasingName;
}

/** Convenience: computes progress and returns the matching entrance style. */
export const entrance = ({ frame, delay, duration, style, easing }: EntranceOptions): CSSProperties =>
  styleForReveal(style, progress(frame, delay, duration, easing));

/**
 * Scene-level in/out transition. Returns the style for a whole scene given
 * the local frame, the scene duration and the transition length.
 */
export const sceneTransitionStyle = (
  type: SceneTransition,
  frame: number,
  durationInFrames: number,
  transitionFrames: number,
  easing: EasingName,
): CSSProperties => {
  if (type === 'none' || transitionFrames <= 0) {
    return {};
  }
  const enter = progress(frame, 0, transitionFrames, easing);
  const exit = 1 - progress(frame, durationInFrames - transitionFrames, transitionFrames, 'ease-in');
  const opacity = Math.min(enter, exit);
  if (opacity >= 1) {
    return {};
  }
  switch (type) {
    case 'slide': {
      const x = (1 - enter) * 140 - (1 - exit) * 140;
      return { opacity, transform: `translateX(${x}px)` };
    }
    case 'scale': {
      const s = enter < 1 ? 0.9 + 0.1 * enter : 1 + 0.06 * (1 - exit);
      return { opacity, transform: `scale(${s})` };
    }
    case 'fade':
    default:
      return { opacity };
  }
};

/**
 * Countdown / CTA pulse: a smooth 1 -> peak -> 1 bump once per second.
 * Returns a scale factor.
 */
export const pulse = (frame: number, fps: number, peak = 1.12): number => {
  const t = (frame % fps) / fps;
  return interpolate(t, [0, 0.15, 0.5, 1], [1, peak, 1, 1], { ...clamp, easing: Easing.out(Easing.quad) });
};

/** Gentle continuous breathing scale used for idle elements (e.g. CTA button). */
export const breathe = (frame: number, fps: number, amount = 0.04, periodSeconds = 1.2): number =>
  1 + amount * Math.sin((frame / (fps * periodSeconds)) * Math.PI * 2);
