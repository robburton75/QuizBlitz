import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { sceneTransitionStyle } from '../utils/animation';
import { getLayoutMetrics } from '../utils/layout';
import { LogoOverlay } from './LogoOverlay';
import { useQuizTheme } from './ThemeProvider';

/**
 * SceneContainer
 *
 * Shared shell for every screen: applies the configured scene in/out
 * transition (config.animation.sceneTransition, length from the theme),
 * pads content into the social-media safe area and optionally shows the
 * corner LogoOverlay (reserving room for it so nothing overlaps).
 */
export interface SceneContainerProps {
  durationInFrames: number;
  transitionFrames: number;
  /** Show the corner logo overlay and reserve space for it. */
  showLogoOverlay: boolean;
  centered?: boolean;
  children: React.ReactNode;
}

export const SceneContainer: React.FC<SceneContainerProps> = ({
  durationInFrames,
  transitionFrames,
  showLogoOverlay,
  centered = false,
  children,
}) => {
  const frame = useCurrentFrame();
  const { config } = useQuizTheme();
  const metrics = getLayoutMetrics(config, showLogoOverlay);
  const transition = sceneTransitionStyle(
    config.animation.sceneTransition,
    frame,
    durationInFrames,
    transitionFrames,
    config.animation.easing,
  );

  return (
    <AbsoluteFill style={transition}>
      {showLogoOverlay ? <LogoOverlay /> : null}
      <AbsoluteFill
        className={`scene ${centered ? 'scene--centered' : ''}`}
        style={{
          paddingTop: metrics.paddingTop,
          paddingBottom: metrics.paddingBottom,
          paddingLeft: metrics.paddingLeft,
          paddingRight: metrics.paddingRight,
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
