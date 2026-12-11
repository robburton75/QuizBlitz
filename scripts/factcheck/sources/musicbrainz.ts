/**
 * MusicBrainz: who recorded a song or released an album. Songs are often covered, so MusicBrainz can confirm an
 * artist but cannot prove an artist wrong: a mismatch is "Unconfirmed", never "Disputed".
 */
import type { SourceClient } from '../http';
import type { Lookup, SourceValue } from '../types';
import { key, parts } from '../text';

export const MUSICBRAINZ = 'MusicBrainz';

interface Credit {
  name?: string;
  artist?: { name?: string; aliases?: Array<{ name: string }> };
}
interface Hit {
  title?: string;
  score?: number;
  'artist-credit'?: Credit[];
  'first-release-date'?: string;
}

const esc = (s: string) => s.replace(/(["\\])/g, '\\$1');

export class MusicBrainz {
  constructor(
    private readonly http: SourceClient,
    private readonly baseUrl: string,
  ) {}

  /**
   * Artists credited on recordings (songs) or release groups (albums) with this title, most frequent first.
   * Famous songs have hundreds of covers, so the original can be missing from the first page of a title search:
   * when the question's answer is given, recordings by that artist are looked for first.
   */
  async artistsOf(title: string, kind: 'song' | 'album', year?: number, answer?: string): Promise<Lookup> {
    const entity = kind === 'album' ? 'release-group' : 'recording';
    const field = entity === 'recording' ? 'recording' : 'releasegroup';
    const find = async (q: string) => {
      const url = `${this.baseUrl}/${entity}?fmt=json&limit=50&query=${encodeURIComponent(q)}`;
      const res = await this.http.getJson<Record<string, Hit[]>>(url);
      return (res?.[kind === 'album' ? 'release-groups' : 'recordings'] ?? []).filter(
        (h) => (h.score ?? 0) >= 80 && h.title && key(h.title) === key(title),
      );
    };
    let hits: Hit[] = [];
    const lead = answer ? parts(answer)[0] : undefined;
    if (lead) hits = await find(`${field}:"${esc(title)}" AND artist:"${esc(lead)}"`);
    if (!hits.length) hits = await find(`${field}:"${esc(title)}"`);
    if (!hits.length) return { values: [], notFound: true, url: searchUrl(title, kind), note: `no ${kind} called "${title}"` };

    const counts = new Map<string, { v: SourceValue; n: number; yearMatch: boolean }>();
    for (const h of hits) {
      const y = Number((h['first-release-date'] ?? '').slice(0, 4));
      for (const c of h['artist-credit'] ?? []) {
        const name = c.artist?.name ?? c.name;
        if (!name) continue;
        const e = counts.get(name) ?? {
          v: { label: name, aliases: [c.name, ...(c.artist?.aliases ?? []).map((a) => a.name)].filter((x): x is string => !!x && x !== name) },
          n: 0,
          yearMatch: false,
        };
        e.n++;
        if (year && y && Math.abs(y - year) <= 1) e.yearMatch = true;
        counts.set(name, e);
      }
    }
    const ranked = [...counts.values()].sort((a, b) => Number(b.yearMatch) - Number(a.yearMatch) || b.n - a.n);
    return { values: ranked.map((r) => r.v), url: searchUrl(title, kind), subject: `${kind} "${title}"` };
  }
}

const searchUrl = (title: string, kind: 'song' | 'album') =>
  `https://musicbrainz.org/search?type=${kind === 'album' ? 'release_group' : 'recording'}&query=${encodeURIComponent(title)}`;
