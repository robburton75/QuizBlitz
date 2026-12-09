import React from 'react';
import { interpolate, interpolateColors, useCurrentFrame, useVideoConfig } from 'remotion';
import type { CountdownStyle } from '../types';
import { progress as progressFn, pulse } from '../utils/animation';
import { useQuizTheme } from './ThemeProvider';

/**
 * CountdownTimer
 *
 * Reusable countdown with three interchangeable styles chosen by
 * theme.animation.countdownStyle (or the `variant` prop):
 *  - "circular":      a solid disc that drains like a pie chart
 *  - "numeric":       a large number that pops every second, with a bar below
 *  - "progress-ring": a thin ring that depletes around the number
 *
 * Duration comes from config (timing.timerSeconds or the per-question
 * override), colours from the theme, the final-seconds pulse from
 * config.animation.
 */
export interface CountdownTimerProps {
  /** Frame (relative to the parent sequence) when the countdown starts. */
  startFrame: number;
  /** Countdown length in frames. */
  durationInFrames: number;
  /** Diameter in px. Defaults to config.layout.timerSize. */
  size?: number;
  /** Override the theme style. */
  variant?: CountdownStyle;
}

export const CountdownTimer: React.FC<CountdownTimerProps> = ({ startFrame, durationInFrames, size, variant }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { theme, config, dangerColor } = useQuizTheme();
  const style = variant ?? theme.animation.countdownStyle;
  const diameter = size ?? config.layout.timerSize;

  const elapsed = Math.max(0, frame - startFrame);
  const remainingFrames = Math.max(0, durationInFrames - elapsed);
  /** 1 -> 0 as time runs out. */
  const remaining = remainingFrames / durationInFrames;
  const seconds = Math.ceil(remainingFrames / fps);
  const totalSeconds = Math.ceil(durationInFrames / fps);

  // Colour shifts from primary to danger across the final seconds.
  const finalFrames = config.animation.pulseFinalSeconds * fps;
  const dangerMix = interpolate(remainingFrames, [0, finalFrames], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const color = interpolateColors(dangerMix, [0, 1], [theme.colors.primary, dangerColor]);

  const inFinal = remainingFrames > 0 && remainingFrames <= finalFrames && frame >= startFrame;
  const pulseScale = config.animation.enableCountdownPulse && inFinal ? pulse(elapsed, fps, 1.1) : 1;

  // Pop in when the scene starts.
  const appear = progressFn(frame, 0, fps * config.animation.entranceSeconds, 'back-out');

  const shared = {
    diameter,
    color,
    remaining,
    seconds: frame < startFrame ? totalSeconds : seconds,
    elapsed,
    fps,
  };

  return (
    <div
      className="timer"
      style={{ width: diameter, height: diameter, transform: `scale(${appear * pulseScale})`, opacity: appear }}
    >
      {style === 'circular' ? <CircularTimer {...shared} /> : null}
      {style === 'numeric' ? <NumericTimer {...shared} /> : null}
      {style === 'progress-ring' ? <RingTimer {...shared} /> : null}
    </div>
  );
};

interface VariantProps {
  diameter: number;
  color: string;
  remaining: number;
  seconds: number;
  elapsed: number;
  fps: number;
}

/** Pie-style disc draining clockwise. */
const CircularTimer: React.FC<VariantProps> = ({ diameter, color, remaining, seconds }) => {
  const { theme } = useQuizTheme();
  const r = diameter / 4;
  const circumference = 2 * Math.PI * r;
  return (
    <>
      <svg width={diameter} height={diameter} viewBox={`0 0 ${diameter} ${diameter}`}>
        <circle cx={diameter / 2} cy={diameter / 2} r={diameter / 2 - 4} fill={theme.colors.surface} stroke={color} strokeWidth={8} />
        {/* A stroke as wide as the radius draws a pie wedge. */}
        <circle
          cx={diameter / 2}
          cy={diameter / 2}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={r * 2 - 28}
          strokeDasharray={circumference}
          strokeDashoffset={circumference * (1 - remaining)}
          transform={`rotate(-90 ${diameter / 2} ${diameter / 2})`}
          opacity={0.9}
        />
      </svg>
      <div className="timer__number text-shadow" style={{ fontSize: diameter * 0.42 }}>
        {seconds}
      </div>
    </>
  );
};

/** Big number that pops each second, with a linear bar underneath. */
const NumericTimer: React.FC<VariantProps> = ({ diameter, color, remaining, seconds, elapsed, fps }) => {
  const { theme, radius } = useQuizTheme();
  const tick = elapsed % fps;
  const pop = interpolate(tick, [0, 6], [1.25, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        borderRadius: radius,
        background: theme.colors.surface,
        border: `6px solid ${color}`,
        overflow: 'hidden',
      }}
    >
      <div className="timer__number text-shadow" style={{ fontSize: diameter * 0.55, color, transform: `scale(${pop})` }}>
        {seconds}
      </div>
      <div
        style={{
          position: 'absolute',
          left: 0,
          bottom: 0,
          height: 14,
          width: `${remaining * 100}%`,
          background: color,
        }}
      />
    </div>
  );
};

/** Thin depleting ring around the number. */
const RingTimer: React.FC<VariantProps> = ({ diameter, color, remaining, seconds }) => {
  const { theme } = useQuizTheme();
  const stroke = diameter * 0.08;
  const r = diameter / 2 - stroke / 2 - 2;
  const circumference = 2 * Math.PI * r;
  return (
    <>
      <svg width={diameter} height={diameter} viewBox={`0 0 ${diameter} ${diameter}`}>
        <circle cx={diameter / 2} cy={diameter / 2} r={r} fill={theme.colors.surface} />
        <circle
          cx={diameter / 2}
          cy={diameter / 2}
          r={r}
          fill="none"
          stroke={theme.colors.textPrimary}
          strokeOpacity={0.15}
          strokeWidth={stroke}
        />
        <circle
          cx={diameter / 2}
          cy={diameter / 2}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={circumference * (1 - remaining)}
          transform={`rotate(-90 ${diameter / 2} ${diameter / 2})`}
          style={{ filter: `drop-shadow(0 0 12px ${color})` }}
        />
      </svg>
      <div className="timer__number" style={{ fontSize: diameter * 0.4, color }}>
        {seconds}
      </div>
    </>
  );
};
