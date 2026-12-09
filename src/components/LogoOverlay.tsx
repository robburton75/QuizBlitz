import React, { type CSSProperties } from 'react';
import { Img, useCurrentFrame } from 'remotion';
import { resolveAsset } from '../utils/assets';
import { progress } from '../utils/animation';
import { useQuizTheme } from './ThemeProvider';

/**
 * LogoOverlay
 *
 * Corner/edge brand mark. The image comes from theme.assets.logo; position,
 * size, opacity, visibility and the optional social handle come from
 * config.branding. Renders nothing when the logo is disabled or missing.
 */
export interface LogoOverlayProps {
  /** Fade the overlay in at the start of the scene. Defaults to true. */
  animate?: boolean;
}

export const LogoOverlay: React.FC<LogoOverlayProps> = ({ animate = true }) => {
  const frame = useCurrentFrame();
  const { theme, config } = useQuizTheme();
  const { branding, layout, animation } = config;
  const src = resolveAsset(theme.assets.logo);

  if (!branding.showLogo || !src) {
    return null;
  }

  const [vertical, horizontal] = branding.logoPosition.split('-') as ['top' | 'bottom', 'left' | 'center' | 'right'];
  const position: CSSProperties = {
    [vertical]: vertical === 'top' ? layout.safeArea.top : layout.safeArea.bottom,
    ...(horizontal === 'center'
      ? { left: 0, right: 0, justifyContent: 'center' }
      : { [horizontal]: horizontal === 'left' ? layout.safeArea.left : layout.safeArea.right }),
    height: branding.logoHeight,
  };

  const opacity = animate
    ? progress(frame, 0, config.video.fps * animation.entranceSeconds, animation.easing) * branding.logoOpacity
    : branding.logoOpacity;

  return (
    <div className="logo-overlay" style={{ ...position, opacity }}>
      <Img src={src} alt={branding.brandName} style={{ height: branding.logoHeight }} />
    </div>
  );
};

/**
 * Large centred logo used on the intro and closing screens.
 */
export const HeroLogo: React.FC<{ style?: CSSProperties }> = ({ style }) => {
  const { theme, config } = useQuizTheme();
  const src = resolveAsset(theme.assets.logo);
  if (!src) {
    return null;
  }
  return <Img className="hero-logo" src={src} alt={config.branding.brandName} style={{ height: config.layout.heroLogoHeight, ...style }} />;
};
