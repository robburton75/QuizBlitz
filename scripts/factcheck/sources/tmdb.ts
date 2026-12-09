/**
 * TMDb (The Movie Database): who plays a character in a film or TV series. Needs a free API key
 * (TMDB_API_KEY: the v3 key, or the v4 "read access token").
 */
import type { SourceClient } from '../http';
import type { Lookup } from '../types';
import { key, normalise } from '../text';

export const TMDB = 'TMDb';

interface SearchHit {
  id: number;
  title?: string;
  name?: string;
  release_date?: string;
  first_air_date?: string;
  popularity?: number;
}

export class Tmdb {
  constructor(
    private readonly http: SourceClient,
    private readonly baseUrl: string,
    private readonly apiKey: string,
  ) {}

  private get(pathAndQuery: string) {
    const bearer = this.apiKey.startsWith('eyJ');
    const sep = pathAndQuery.includes('?') ? '&' : '?';
    const url = `${this.baseUrl}${pathAndQuery}${bearer ? '' : `${sep}api_key=${encodeURIComponent(this.apiKey)}`}`;
    return this.http.getJson<Record<string, unknown>>(url, {
      headers: bearer ? { Authorization: `Bearer ${this.apiKey}` } : {},
      cacheKey: `${this.baseUrl}${pathAndQuery}`, // the key is never written to the cache
    });
  }

  /** Actors who play `character` in `work` (a film, or a TV series when tv is set). */
  async actorsFor(character: string, work: string, tv: boolean, year?: number): Promise<Lookup> {
    const kind = tv ? 'tv' : 'movie';
    const search = (await this.get(
      `/search/${kind}?include_adult=false&language=en-US&query=${encodeURIComponent(work)}${year && !tv ? `&year=${year}` : ''}`,
    )) as { results?: SearchHit[] } | null;
    const hits = (search?.results ?? []).filter((h) => key(h.title ?? h.name ?? '') === key(work));
    const hit = hits[0] ?? search?.results?.[0];
    if (!hit) return { values: [], notFound: true, note: `TMDb has no ${tv ? 'series' : 'film'} called "${work}"` };

    const credits = (await this.get(tv ? `/tv/${hit.id}/aggregate_credits` : `/movie/${hit.id}/credits`)) as {
      cast?: Array<{ name: string; character?: string; roles?: Array<{ character?: string }> }>;
    } | null;
    const want = normalise(character);
    const cast = (credits?.cast ?? []).filter((c) => {
      const roles = c.roles?.map((r) => r.character ?? '') ?? [c.character ?? ''];
      return roles.some((r) => {
        const n = normalise(r);
        return n === want || n.split(/ ?\/ ?/).includes(want) || ` ${n} `.includes(` ${want} `);
      });
    });
    const url = `https://www.themoviedb.org/${kind}/${hit.id}`;
    const subject = `${hit.title ?? hit.name} (${(hit.release_date ?? hit.first_air_date ?? '').slice(0, 4)})`;
    if (!cast.length) return { values: [], url, subject, note: `no cast member credited as "${character}"` };
    return { values: cast.map((c) => ({ label: c.name })), url, subject };
  }
}
