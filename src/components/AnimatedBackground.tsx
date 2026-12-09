import React, { useMemo } from 'react';
import { AbsoluteFill, Img, interpolate, random, useCurrentFrame, useVideoConfig } from 'remotion';
import type { BackgroundEffect } from '../types';
import { resolveAsset } from '../utils/assets';
import { useQuizTheme } from './ThemeProvider';

/**
 * AnimatedBackground
 *
 * Theme-driven background made of two layers:
 *  1. Base layer from theme.background.type: "solid" | "gradient" | "image".
 *  2. Optional subtle motion layer from theme.background.effect:
 *     "particles" | "bokeh" | "grid" | "waves" | "none".
 *
 * Motion can be switched off globally with config.animation.enableBackgroundMotion,
 * which yields a static background. All randomness uses Remotion's seeded
 * `random()` so every render is identical.
 */
export const AnimatedBackground: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const { theme, config } = useQuizTheme();

  const background = theme.background ?? { type: 'gradient' as const };
  const motion = config.animation.enableBackgroundMotion;
  const t = motion ? frame : 0;
  const intensity = background.effectIntensity ?? 0.5;

  const stops = background.gradientStops?.length
    ? background.gradientStops
    : [theme.colors.background, theme.colors.secondary];
  // Slowly rotate the gradient angle across the whole video for a living feel.
  const baseAngle = background.gradientAngle ?? 160;
  const angle = motion ? baseAngle + interpolate(frame, [0, durationInFrames], [-12, 12]) : baseAngle;

  const imageUrl = resolveAsset(theme.assets.backgroundImage);
  // Gentle Ken Burns zoom on image backgrounds.
  const zoom = motion ? interpolate(frame, [0, durationInFrames], [1.0, 1.12]) : 1;

  return (
    <AbsoluteFill style={{ backgroundColor: theme.colors.background }}>
      {background.type === 'gradient' ? (
        <AbsoluteFill style={{ background: `linear-gradient(${angle}deg, ${stops.join(', ')})` }} />
      ) : null}

      {background.type === 'image' && imageUrl ? (
        <AbsoluteFill>
          <Img
            src={imageUrl}
            style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${zoom})` }}
          />
          <AbsoluteFill style={{ backgroundColor: '#000', opacity: background.overlayOpacity ?? 0.45 }} />
        </AbsoluteFill>
      ) : null}

      <EffectLayer effect={background.effect ?? 'none'} frame={t} fps={fps} intensity={intensity} />

      {/* Soft radial glow in the theme's primary colour to add depth. */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% ${35 + 5 * Math.sin(t / (fps * 3))}%, color-mix(in srgb, ${theme.colors.primary} 22%, transparent), transparent 60%)`,
        }}
      />
      {/* Vignette keeps edges dark so text stays legible on any background. */}
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.45) 100%)' }} />
    </AbsoluteFill>
  );
};

interface EffectLayerProps {
  effect: BackgroundEffect;
  frame: number;
  fps: number;
  intensity: number;
}

const EffectLayer: React.FC<EffectLayerProps> = ({ effect, frame, fps, intensity }) => {
  switch (effect) {
    case 'particles':
      return <Particles frame={frame} fps={fps} intensity={intensity} />;
    case 'bokeh':
      return <Bokeh frame={frame} fps={fps} intensity={intensity} />;
    case 'grid':
      return <Grid frame={frame} fps={fps} intensity={intensity} />;
    case 'waves':
      return <Waves frame={frame} fps={fps} intensity={intensity} />;
    case 'none':
    default:
      return null;
  }
};

type LayerProps = Omit<EffectLayerProps, 'effect'>;

/** Small dots drifting upwards. */
const Particles: React.FC<LayerProps> = ({ frame, fps, intensity }) => {
  const { theme } = useQuizTheme();
  const { width, height } = useVideoConfig();
  const count = Math.round(20 + 40 * intensity);
  const particles = useMemo(
    () =>
      new Array(count).fill(0).map((_, i) => ({
        x: random(`px-${i}`) * width,
        y: random(`py-${i}`) * height,
        size: 4 + random(`ps-${i}`) * 10,
        speed: 20 + random(`pv-${i}`) * 60,
        color: random(`pc-${i}`) > 0.5 ? theme.colors.accent : theme.colors.primary,
      })),
    [count, width, height, theme.colors.accent, theme.colors.primary],
  );
  const seconds = frame / fps;
  return (
    <AbsoluteFill>
      {particles.map((p, i) => {
        const y = (((p.y - seconds * p.speed) % height) + height) % height;
        const x = p.x + Math.sin(seconds + i) * 14;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: x,
              top: y,
              width: p.size,
              height: p.size,
              borderRadius: '50%',
              background: p.color,
              opacity: 0.25 + 0.45 * intensity,
              boxShadow: `0 0 ${p.size * 2}px ${p.color}`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

/** Large, blurred circles slowly floating. */
const Bokeh: React.FC<LayerProps> = ({ frame, fps, intensity }) => {
  const { theme } = useQuizTheme();
  const { width, height } = useVideoConfig();
  const circles = useMemo(() => {
    const palette = [theme.colors.primary, theme.colors.accent, theme.colors.secondary];
    return new Array(9).fill(0).map((_, i) => ({
        x: random(`bx-${i}`) * width,
        y: random(`by-${i}`) * height,
        r: 140 + random(`br-${i}`) * 260,
        phase: random(`bp-${i}`) * Math.PI * 2,
        color: palette[i % palette.length],
      }));
  }, [width, height, theme.colors.primary, theme.colors.accent, theme.colors.secondary]);
  const seconds = frame / fps;
  return (
    <AbsoluteFill style={{ filter: 'blur(60px)' }}>
      {circles.map((c, i) => (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: c.x - c.r + Math.sin(seconds * 0.4 + c.phase) * 60,
            top: c.y - c.r + Math.cos(seconds * 0.3 + c.phase) * 80,
            width: c.r * 2,
            height: c.r * 2,
            borderRadius: '50%',
            background: c.color,
            opacity: 0.12 + 0.3 * intensity,
          }}
        />
      ))}
    </AbsoluteFill>
  );
};

/** Perspective grid scrolling towards the viewer (sci-fi look). */
const Grid: React.FC<LayerProps> = ({ frame, fps, intensity }) => {
  const { theme } = useQuizTheme();
  const cell = 120;
  const offset = ((frame / fps) * 40) % cell;
  return (
    <AbsoluteFill style={{ perspective: 900, overflow: 'hidden' }}>
      <div
        style={{
          position: 'absolute',
          left: '-50%',
          width: '200%',
          bottom: '-10%',
          height: '70%',
          transform: 'rotateX(62deg)',
          transformOrigin: 'bottom center',
          backgroundImage: `linear-gradient(${theme.colors.accent} 2px, transparent 2px), linear-gradient(90deg, ${theme.colors.accent} 2px, transparent 2px)`,
          backgroundSize: `${cell}px ${cell}px`,
          backgroundPosition: `0px ${offset}px`,
          opacity: 0.1 + 0.25 * intensity,
          maskImage: 'linear-gradient(to top, black 10%, transparent 90%)',
          WebkitMaskImage: 'linear-gradient(to top, black 10%, transparent 90%)',
        }}
      />
    </AbsoluteFill>
  );
};

/** Layered sine waves rolling across the lower half. */
const Waves: React.FC<LayerProps> = ({ frame, fps, intensity }) => {
  const { theme } = useQuizTheme();
  const { width, height } = useVideoConfig();
  const seconds = frame / fps;
  const layers = [
    { color: theme.colors.primary, amp: 50, len: 540, speed: 0.6, base: 0.72 },
    { color: theme.colors.accent, amp: 36, len: 380, speed: -0.45, base: 0.8 },
    { color: theme.colors.secondary, amp: 60, len: 720, speed: 0.3, base: 0.88 },
  ];
  const buildPath = (amp: number, len: number, phase: number, baseY: number) => {
    const points: string[] = [];
    for (let x = 0; x <= width; x += 20) {
      const y = baseY + Math.sin((x / len) * Math.PI * 2 + phase) * amp;
      points.push(`${x},${y.toFixed(1)}`);
    }
    return `M0,${height} L${points.join(' L')} L${width},${height} Z`;
  };
  return (
    <AbsoluteFill>
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
        {layers.map((l, i) => (
          <path
            key={i}
            d={buildPath(l.amp, l.len, seconds * l.speed * Math.PI, height * l.base)}
            fill={l.color}
            opacity={0.12 + 0.25 * intensity}
          />
        ))}
      </svg>
    </AbsoluteFill>
  );
};
