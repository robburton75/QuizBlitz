import type { MusicTrack, QuizVideo, Theme, VideoConfig } from '../types';

/**
 * Background-music selection.
 *
 * With `config.audio.musicSelection` set to "rotate" (the default) every video
 * gets one track from `config.audio.musicLibrary`:
 *
 * - The batch and render scripts pass a rotation index (the job's position in
 *   the batch). Every run of N videos plays each of the N tracks once, in an
 *   order reshuffled for every round, so neighbouring videos never share a
 *   track and the music doesn't fall into step with a repeating category
 *   pattern (e.g. geography always getting the same track).
 * - Without an index (Remotion Studio, plain `npx remotion render`), the track
 *   is picked from a hash of the quiz id, so the same quiz always gets the
 *   same track.
 *
 * A render job can pin a track with `"music": "<track id or file>"`.
 * With "theme", or an empty library, the theme's `assets.music` is used.
 */

export interface SelectedMusic {
  /** Library id, or the file name when the track isn't in the library. */
  id: string;
  file: string;
}

/** FNV-1a: small, stable string hash (same result in Node and the browser). */
export const hashString = (value: string): number => {
  let h = 0x811c9dc5;
  for (let i = 0; i < value.length; i++) {
    h ^= value.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
};

/** Seeded shuffle of 0..n-1 for one round of the rotation. */
const roundOrder = (n: number, round: number): number[] => {
  const order = Array.from({ length: n }, (_, i) => i);
  let seed = hashString(`round-${round}`);
  for (let i = n - 1; i > 0; i--) {
    seed = Math.imul(seed ^ (seed >>> 15), 0x2c1b3c6d) >>> 0;
    const j = seed % (i + 1);
    [order[i], order[j]] = [order[j], order[i]];
  }
  return order;
};

/**
 * Library position for the `index`-th video: each round of `n` videos uses
 * every track once, and a round never starts with the track that ended the
 * previous one.
 */
export const rotationSlot = (index: number, n: number): number => {
  if (n <= 2) return index % n;
  const round = Math.floor(index / n);
  const order = roundOrder(n, round);
  // Only positions 0 and 1 are ever swapped, so the previous round's last track is just its shuffle's last.
  if (round > 0 && order[0] === roundOrder(n, round - 1)[n - 1]) [order[0], order[1]] = [order[1], order[0]];
  return order[index % n];
};

const fromFile = (file: string): SelectedMusic => ({ id: file.replace(/^.*\//, '').replace(/\.[a-z0-9]+$/i, ''), file });

export interface MusicOptions {
  /** A track id from the library, or an audio file path / URL. Wins over everything else. */
  track?: string;
  /** Position in the rotation (e.g. the job's index in a batch). */
  rotationIndex?: number;
}

export const selectMusic = (
  quiz: QuizVideo,
  theme: Theme,
  config: VideoConfig,
  options: MusicOptions = {},
): SelectedMusic | null => {
  const { audio } = config;
  if (!audio.enableMusic) return null;
  const library: MusicTrack[] = audio.musicLibrary ?? [];

  if (options.track) {
    const pinned = library.find((t) => t.id === options.track);
    return pinned ? { id: pinned.id, file: pinned.file } : fromFile(options.track);
  }

  if ((audio.musicSelection ?? 'rotate') === 'rotate' && library.length > 0) {
    const track =
      options.rotationIndex !== undefined && Number.isFinite(options.rotationIndex)
        ? library[rotationSlot(Math.abs(Math.trunc(options.rotationIndex)), library.length)]
        : library[hashString(quiz.id ?? `${quiz.category}|${quiz.intro.hook}`) % library.length];
    return { id: track.id, file: track.file };
  }

  return theme.assets.music ? fromFile(theme.assets.music) : null;
};
