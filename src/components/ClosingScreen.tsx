import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import type { OutroContent } from '../types';
import { breathe, entrance } from '../utils/animation';
import { getLayoutMetrics } from '../utils/layout';
import { FittedText, measureFittedHeight } from './FittedText';
import { HeroLogo } from './LogoOverlay';
import { SceneContainer } from './SceneContainer';
import { useQuizTheme } from './ThemeProvider';

/**
 * ClosingScreen
 *
 * Engagement outro. Deliberately shows no score, answer count or
 * performance tracking: only the closing message, the secondary engagement
 * line, the call to action and branding, all taken from data/config.
 */
export interface ClosingScreenProps {
  outro: OutroContent;
  durationInFrames: number;
  transitionFrames: number;
}

const CTA_PADDING_X = 56;
const CTA_PADDING_Y = 30;
const HANDLE_HEIGHT = 44;

export const ClosingScreen: React.FC<ClosingScreenProps> = ({ outro, durationInFrames, transitionFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const themeContext = useQuizTheme();
  const { config, entranceStyle } = themeContext;
  const { animation, branding, layout } = config;

  const heroLogo = branding.showLogoOnOutro;
  const metrics = getLayoutMetrics(config, !heroLogo);
  const entranceFrames = animation.entranceSeconds * fps;
  const stagger = Math.max(animation.staggerSeconds * fps * 2, 4);

  const sub = outro.closingSubMessage?.trim();
  const cta = outro.callToAction?.trim();
  const handle = branding.handle?.trim();
  const strapline = branding.strapline?.trim();
  const ctaWidth = metrics.contentWidth - CTA_PADDING_X * 2;

  // ---- Vertical budget -------------------------------------------------------
  const straplineHeight = strapline
    ? measureFittedHeight(themeContext, { text: strapline, role: 'label', font: 'heading', maxWidth: metrics.contentWidth, uppercase: true, letterSpacingEm: 0.12 })
    : 0;
  const subHeight = sub
    ? measureFittedHeight(themeContext, { text: sub, role: 'closingSub', font: 'body', maxWidth: metrics.contentWidth })
    : 0;
  const ctaHeight = cta
    ? measureFittedHeight(themeContext, { text: cta, role: 'cta', font: 'heading', maxWidth: ctaWidth }) + CTA_PADDING_Y * 2
    : 0;
  const sections = 1 + (heroLogo ? 1 : 0) + (strapline ? 1 : 0) + (sub ? 1 : 0) + (cta ? 1 : 0) + (handle ? 1 : 0);
  const closingMaxHeight =
    metrics.contentHeight -
    (heroLogo ? layout.heroLogoHeight : 0) -
    straplineHeight -
    subHeight -
    ctaHeight -
    (handle ? HANDLE_HEIGHT : 0) -
    layout.gap * (sections - 1) -
    // Headroom for the CTA pulse so it never touches neighbours.
    24;

  const step = (n: number, style = entranceStyle) =>
    entrance({ frame, delay: n * stagger, duration: entranceFrames, style, easing: animation.easing });
  const ctaScale = animation.enableCtaPulse ? breathe(frame, fps, 0.035) : 1;
  const ctaEntrance = step(3, 'scale');

  return (
    <SceneContainer
      durationInFrames={durationInFrames}
      transitionFrames={transitionFrames}
      showLogoOverlay={!heroLogo}
      centered
    >
      {heroLogo ? (
        <div style={step(0, 'scale')}>
          <HeroLogo />
        </div>
      ) : null}

      {strapline ? (
        <FittedText
          text={strapline}
          role="label"
          font="heading"
          maxWidth={metrics.contentWidth}
          uppercase
          letterSpacingEm={0.12}
          className="strapline"
          style={step(0.5, 'fade')}
        />
      ) : null}

      <FittedText
        text={outro.closingMessage}
        role="closing"
        font="heading"
        maxWidth={metrics.contentWidth}
        maxHeight={Math.max(0, closingMaxHeight)}
        className="text-heading text-shadow"
        style={step(1)}
      />

      {sub ? (
        <FittedText
          text={sub}
          role="closingSub"
          font="body"
          maxWidth={metrics.contentWidth}
          className="accent-text"
          style={step(2, 'fade')}
        />
      ) : null}

      {cta ? (
        <div
          className="cta"
          style={{
            padding: `${CTA_PADDING_Y}px ${CTA_PADDING_X}px`,
            ...ctaEntrance,
            transform: `${ctaEntrance.transform ?? ''} scale(${ctaScale})`,
          }}
        >
          <FittedText text={cta} role="cta" font="heading" maxWidth={ctaWidth} />
        </div>
      ) : null}

      {handle ? (
        <div className="handle" style={{ height: HANDLE_HEIGHT, ...step(4, 'fade') }}>
          {handle}
        </div>
      ) : null}
    </SceneContainer>
  );
};
