import { staticFile } from 'remotion';

/**
 * Resolves an asset reference from a theme or config.
 *
 * - Absolute URLs (http, https, data:) are returned untouched, so themes can
 *   point to a CDN.
 * - Anything else is treated as a path inside /public and passed through
 *   Remotion's `staticFile()`, which works in the Studio and during renders.
 */
export const resolveAsset = (ref: string | undefined | null): string | null => {
  if (!ref) {
    return null;
  }
  if (/^(https?:|data:|blob:)/i.test(ref)) {
    return ref;
  }
  return staticFile(ref.replace(/^\/+/, '').replace(/^public\//, ''));
};
