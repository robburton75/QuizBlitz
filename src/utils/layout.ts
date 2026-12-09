import type { VideoConfig } from '../types';

/**
 * Structural layout metrics.
 *
 * These are geometry rules (paddings, marker sizes), not branding: colours,
 * fonts and copy never appear here. Components use the same numbers for both
 * their inline styles and the auto-fit text calculations, so measured and
 * rendered text boxes can never drift apart.
 */
/** Border width of cards and options; mirrors global.css. */
export const CARD_BORDER = 3;
export const CARD_PADDING_X = 48;
export const CARD_PADDING_Y = 40;
export const OPTION_PADDING_X = 28;
export const OPTION_PADDING_Y = 22;
export const OPTION_MARKER_SIZE = 72;
export const OPTION_MARKER_GAP = 26;
export const HEADER_HEIGHT = 96;

export interface LayoutMetrics {
  width: number;
  height: number;
  /** Width available to content inside the safe area. */
  contentWidth: number;
  /** Height available to content inside the safe area (minus space reserved for the logo). */
  contentHeight: number;
  paddingTop: number;
  paddingBottom: number;
  paddingLeft: number;
  paddingRight: number;
}

/**
 * Computes the content box of a scene.
 * @param reserveLogo when true, space for the corner logo overlay is reserved at
 *   the top or bottom (depending on its configured position).
 */
export const getLayoutMetrics = (config: VideoConfig, reserveLogo: boolean): LayoutMetrics => {
  const { width, height } = config.video;
  const { safeArea, gap } = config.layout;
  const { logoPosition, logoHeight, showLogo } = config.branding;
  const reserve = reserveLogo && showLogo ? logoHeight + gap : 0;
  const paddingTop = safeArea.top + (logoPosition.startsWith('top') ? reserve : 0);
  const paddingBottom = safeArea.bottom + (logoPosition.startsWith('bottom') ? reserve : 0);
  return {
    width,
    height,
    contentWidth: width - safeArea.left - safeArea.right,
    contentHeight: height - paddingTop - paddingBottom,
    paddingTop,
    paddingBottom,
    paddingLeft: safeArea.left,
    paddingRight: safeArea.right,
  };
};

/** Width available to text inside a card of the given outer width. */
export const cardTextWidth = (outerWidth: number): number => outerWidth - CARD_BORDER * 2 - CARD_PADDING_X * 2;

/** Width available to the text of an answer option of the given outer width. */
export const optionTextWidth = (outerWidth: number): number =>
  outerWidth - CARD_BORDER * 2 - OPTION_PADDING_X * 2 - OPTION_MARKER_SIZE - OPTION_MARKER_GAP;
