/** OMDb: film director and release year, as a second opinion to Wikidata. Needs a free key (OMDB_API_KEY). */
import type { SourceClient } from '../http';
import type { Lookup } from '../types';

export const OMDB = 'OMDb';

export class Omdb {
  constructor(
    private readonly http: SourceClient,
    private readonly baseUrl: string,
    private readonly apiKey: string,
  ) {}

  private async film(title: string, year?: number) {
    const q = `t=${encodeURIComponent(title)}&type=movie${year ? `&y=${year}` : ''}`;
    const res = (await this.http.getJson<Record<string, string>>(`${this.baseUrl}?${q}&apikey=${encodeURIComponent(this.apiKey)}`, {
      cacheKey: `${this.baseUrl}?${q}`,
    })) as Record<string, string> | null;
    return res && res.Response !== 'False' ? res : null;
  }

  async field(title: string, field: 'Director' | 'Year' | 'Actors', year?: number): Promise<Lookup> {
    const f = (await this.film(title, year)) ?? (year ? await this.film(title) : null);
    if (!f) return { values: [], notFound: true, note: `OMDb has no film called "${title}"` };
    const url = f.imdbID ? `https://www.imdb.com/title/${f.imdbID}/` : undefined;
    const values = (f[field] ?? '')
      .split(',')
      .map((s) => s.replace(/\(.*?\)/g, '').trim())
      .filter((s) => s && s !== 'N/A')
      .map((label) => ({ label: field === 'Year' ? label.slice(0, 4) : label }));
    return { values, url, subject: `${f.Title} (${f.Year})` };
  }
}
