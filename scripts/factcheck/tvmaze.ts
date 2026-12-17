/** TVmaze public API. Only catalogue page numbers and numeric show IDs leave the machine. */
import type { FactCheckConfig } from './config';
import { SourceClient } from './http';
import type { Credit, Show } from './tv-search';

const base = 'https://api.tvmaze.com/shows';
const options = { notFoundIsNull: true, min429WaitMs: 10_000 };
type Listing = Omit<Show, 'summary'> & {
  summary: string | null;
  _links?: { previousepisode?: { name?: string } };
};
type Details = { id: number; _embedded: {
  cast: { person: { name: string }; character: { name: string } }[];
  crew: { type: string; person: { name: string } }[];
} };

export function tvClient(cfg: FactCheckConfig, request = globalThis.fetch) {
  return new SourceClient('TVmaze', { ...cfg, retries: Math.min(2, cfg.retries) }, 1, request);
}

export async function catalogue(client: SourceClient, originalSize?: number) {
  const shows: Show[] = [];
  const today = new Date().toISOString().slice(0, 10);
  const seen = new Set<number>();
  for (let page = 0; page < 500; page++) {
    const items = await client.getJson<Listing[]>(base + '?page=' + page, options);
    if (items === null && shows.length) {
      if (originalSize === undefined || shows.length === originalSize) return shows;
      // Some shows already listed in the cached index may have premiered since the scan.
      // Remove whole premiere dates only, preserving the original order within the index.
      const cutoff = shows.map((s) => s.premiered).sort()[originalSize - 1];
      const original = shows.filter((s) => s.premiered <= cutoff);
      if (original.length !== originalSize) throw new Error('The cached TVmaze index differs from the original scan.');
      return original;
    }
    if (!Array.isArray(items) || items.length > 250) throw new Error('Invalid TVmaze page ' + page);
    for (const s of items) {
      if (!Number.isSafeInteger(s.id) || s.id < 1 || seen.has(s.id) ||
          typeof s.name !== 'string' || !s.url?.startsWith('https://www.tvmaze.com/shows/' + s.id + '/'))
        throw new Error('Invalid or repeated TVmaze show on page ' + page);
      seen.add(s.id);
      if (!s.premiered || s.premiered > today) continue;
      shows.push({
        id: s.id, name: s.name, url: s.url, premiered: s.premiered, ended: s.ended,
        summary: (s.summary ?? '').replace(/<[^>]*>/g, ' ').replace(/&amp;/gi, '&').replace(/\s+/g, ' ').trim(),
        lastEpisode: s._links?.previousepisode?.name,
      });
    }
    if ((page + 1) % 25 === 0) console.log('TVmaze pages read', page + 1, 'shows', shows.length);
  }
  throw new Error('TVmaze index exceeded 500 pages. Check the catalogue limit before continuing.');
}

export async function showCredits(client: SourceClient, id: number): Promise<Credit[]> {
  if (!Number.isSafeInteger(id) || id < 1) throw new Error('Invalid TVmaze ID.');
  const result = await client.getJson<Details>(base + '/' + id + '?embed[]=cast&embed[]=crew', options);
  if (!result) return []; // Deleted since the index was cached.
  const data = result._embedded;
  if (result.id !== id || !Array.isArray(data?.cast) || !Array.isArray(data?.crew))
    throw new Error('Invalid TVmaze credits for show ' + id);
  const credits: Credit[] = [];
  for (const { person, character } of data.cast)
    if (person?.name && character?.name) credits.push({ person: person.name, role: character.name, type: 'Cast' });
  for (const { type, person } of data.crew)
    if (type === 'Creator' && person?.name) credits.push({ person: person.name, role: type, type });
  return credits;
}
