/**
 * REST Countries: capital, currencies and languages of a country. Uses API v5 when RESTCOUNTRIES_API_KEY is
 * set (restcountries.com now issues free keys), otherwise the key-less v3.1 API. Responses are read defensively
 * because the two versions shape their data differently.
 */
import type { SourceClient } from '../http';
import type { Lookup, SourceValue } from '../types';
import { key } from '../text';

export const RESTCOUNTRIES = 'REST Countries';
export type CountryFact = 'capital' | 'currency' | 'language';

type Obj = Record<string, unknown>;
const isObj = (x: unknown): x is Obj => !!x && typeof x === 'object' && !Array.isArray(x);
const str = (x: unknown) => (typeof x === 'string' ? x : undefined);

/** Every string under a value: ["Kuwait City"], {"KWD": {"name": "Kuwaiti dinar"}} -> names, etc. */
const names = (x: unknown, prefer: string[]): string[] => {
  if (typeof x === 'string') return [x];
  if (Array.isArray(x)) return x.flatMap((y) => names(y, prefer));
  if (isObj(x)) {
    for (const p of prefer) if (str(x[p])) return [x[p] as string];
    return Object.values(x).flatMap((y) => names(y, prefer));
  }
  return [];
};

export class RestCountries {
  constructor(
    private readonly http: SourceClient,
    private readonly baseUrl: string,
    private readonly keyedBaseUrl: string,
    private readonly apiKey?: string,
  ) {}

  private async find(country: string): Promise<{ record: Obj; url: string } | null> {
    if (this.apiKey) {
      const path = `/name?q=${encodeURIComponent(country)}`;
      const res = await this.http.getJson<Obj>(`${this.keyedBaseUrl}${path}`, {
        headers: { Authorization: `Bearer ${this.apiKey}` },
        cacheKey: `${this.keyedBaseUrl}${path}`,
        notFoundIsNull: true,
      });
      const data = isObj(res?.data) ? (res!.data as Obj) : res;
      const list = (Array.isArray(data?.objects) ? data!.objects : Array.isArray(data) ? data : []) as Obj[];
      const record = pickCountry(list, country);
      return record ? { record, url: `${this.keyedBaseUrl}${path}` } : null;
    }
    const url = `${this.baseUrl}/name/${encodeURIComponent(country)}?fields=name,capital,currencies,languages,altSpellings`;
    const list = await this.http.getJson<Obj[]>(url, { notFoundIsNull: true });
    const record = pickCountry(Array.isArray(list) ? list : [], country);
    return record ? { record, url } : null;
  }

  async fact(country: string, fact: CountryFact): Promise<Lookup> {
    const found = await this.find(country);
    if (!found) return { values: [], notFound: true, note: `REST Countries has no country called "${country}"` };
    const r = found.record;
    let values: string[];
    if (fact === 'capital') values = names(r.capitals ?? r.capital, ['name']);
    else if (fact === 'currency') values = names(r.currencies, ['name']);
    else values = names(r.languages, ['name', 'english', 'en', 'englishName', 'english_name']).filter((s) => !/^[a-z]{2,3}(-[A-Za-z]+)?$/.test(s));
    const unique = [...new Set(values)].map((label): SourceValue => ({ label }));
    return { values: unique, url: found.url, subject: names(r.names ?? r.name, ['common'])[0] ?? country };
  }
}

const pickCountry = (list: Obj[], country: string): Obj | undefined => {
  const want = key(country);
  const all = (r: Obj) => names([r.names ?? r.name, r.altSpellings], ['common', 'official']).map(key);
  return list.find((r) => all(r).includes(want)) ?? (list.length === 1 ? list[0] : undefined);
};
