import type { FontSource } from '../types';
import { resolveAsset } from './assets';

/**
 * Loads theme font files with the CSS Font Loading API.
 *
 * Each unique (family, url, weight, style) is loaded once per browser tab and
 * shared between all compositions, so switching themes in the Studio or
 * rendering many frames in parallel never re-downloads a font.
 */
const loaded = new Map<string, Promise<void>>();

const formatFor = (url: string): string => {
  const ext = url.split('?')[0].split('.').pop()?.toLowerCase();
  switch (ext) {
    case 'woff2':
      return 'woff2';
    case 'woff':
      return 'woff';
    case 'otf':
      return 'opentype';
    default:
      return 'truetype';
  }
};

const loadOne = (source: FontSource): Promise<void> => {
  const url = resolveAsset(source.url);
  if (!url) {
    return Promise.resolve();
  }
  const key = JSON.stringify([source.family, url, source.weight, source.style]);
  const existing = loaded.get(key);
  if (existing) {
    return existing;
  }
  const promise = new FontFace(source.family, `url("${url}") format("${formatFor(url)}")`, {
    weight: source.weight ?? '400',
    style: source.style ?? 'normal',
  })
    .load()
    .then((face) => {
      document.fonts.add(face);
    });
  loaded.set(key, promise);
  return promise;
};

/** Loads every font of a theme. Resolves when all are ready to be measured and drawn. */
export const loadFonts = async (sources: FontSource[] | undefined): Promise<void> => {
  if (!sources?.length || typeof document === 'undefined') {
    return;
  }
  await Promise.all(sources.map(loadOne));
  await document.fonts.ready;
};
