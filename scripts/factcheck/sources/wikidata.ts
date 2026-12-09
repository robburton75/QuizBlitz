/**
 * Wikidata: structured facts for almost everything (capitals, authors, directors, elements, awards ...).
 * Two steps per lookup: find candidate items by name (wbsearchentities, which knows other spellings), then read
 * the property from the first candidate that has it, with one SPARQL query. Statements with an end date or a
 * deprecated rank are left out, so "current" facts are current.
 */
import type { SourceClient } from '../http';
import type { Lookup, SourceValue } from '../types';

export const WIKIDATA = 'Wikidata';
const API = 'https://www.wikidata.org/w/api.php';

interface SparqlBinding {
  [v: string]: { type: string; value: string; datatype?: string } | undefined;
}
interface SparqlResult {
  results: { bindings: SparqlBinding[] };
}

const qid = (uri: string) => uri.slice(uri.lastIndexOf('/') + 1);
const lit = (s: string) => JSON.stringify(s); // SPARQL string literal (JSON escaping is valid here)

export const itemUrl = (id: string) => `https://www.wikidata.org/wiki/${id}`;

export class Wikidata {
  constructor(
    private readonly http: SourceClient,
    private readonly sparqlUrl: string,
  ) {}

  /** Candidate item ids for a name, best first. */
  async search(name: string, limit = 7): Promise<Array<{ id: string; label: string }>> {
    const url = `${API}?action=wbsearchentities&format=json&language=en&uselang=en&type=item&limit=${limit}&search=${encodeURIComponent(name)}`;
    const res = await this.http.getJson<{ search?: Array<{ id: string; label?: string }> }>(url);
    return (res?.search ?? []).map((s) => ({ id: s.id, label: s.label ?? s.id }));
  }

  async sparql(query: string, timeSensitive = false): Promise<SparqlBinding[]> {
    const url = `${this.sparqlUrl}?format=json&query=${encodeURIComponent(query)}`;
    const res = await this.http.getJson<SparqlResult>(url, {
      headers: { Accept: 'application/sparql-results+json' },
      timeSensitive,
    });
    return res?.results?.bindings ?? [];
  }

  /**
   * The values of `prop` for the best item called `name`.
   *  types     the item must be an instance of one of these (e.g. country)
   *  within    the item must be in this country (P17), by English name
   *  year      prefer the item whose publication date / inception / start is this year (+/- 1)
   *  current   leave out statements that have ended (P582 end time)
   */
  async valuesOf(opts: {
    name: string;
    prop: string;
    types?: string[];
    within?: string;
    year?: number;
    current?: boolean;
    timeSensitive?: boolean;
  }): Promise<Lookup> {
    const candidates = await this.search(opts.name);
    if (!candidates.length) return { values: [], notFound: true, note: `no Wikidata item called "${opts.name}"` };
    const ids = candidates.map((c) => `wd:${c.id}`).join(' ');
    const typeFilter = opts.types?.length
      ? `FILTER EXISTS { ?item wdt:P31 ?type . VALUES ?type { ${opts.types.map((t) => `wd:${t}`).join(' ')} } }`
      : '';
    const withinFilter = opts.within
      ? `FILTER EXISTS { ?item wdt:P17|wdt:P131 ?in . ?in rdfs:label|skos:altLabel ${lit(opts.within)}@en }`
      : '';
    const yearPart = opts.year ? 'OPTIONAL { ?item wdt:P577|wdt:P571|wdt:P580 ?when . }' : '';
    const query = `
SELECT ?item ?value ?valueLabel ?alt ?when WHERE {
  VALUES ?item { ${ids} }
  ?item p:${opts.prop} ?st . ?st ps:${opts.prop} ?value ; wikibase:rank ?rank .
  FILTER(?rank != wikibase:DeprecatedRank)
  ${opts.current ? 'FILTER NOT EXISTS { ?st pq:P582 ?end . FILTER(?end < NOW()) }' : ''}
  ${typeFilter}
  ${withinFilter}
  ${yearPart}
  OPTIONAL { ?value rdfs:label ?valueLabel . FILTER(LANG(?valueLabel) = "en") }
  OPTIONAL { ?value skos:altLabel ?alt . FILTER(LANG(?alt) = "en") }
}`;
    const rows = await this.sparql(query, opts.timeSensitive);

    // Group by item, keeping the search order.
    const byItem = new Map<string, { values: Map<string, SourceValue>; years: Set<number> }>();
    for (const r of rows) {
      const id = qid(r.item!.value);
      const entry = byItem.get(id) ?? { values: new Map(), years: new Set<number>() };
      byItem.set(id, entry);
      if (r.when) entry.years.add(Number(r.when.value.slice(0, r.when.value.indexOf('-', 1))));
      const v = r.value!;
      const label = r.valueLabel?.value ?? (v.type === 'uri' ? qid(v.value) : formatLiteral(v.value, v.datatype));
      const k = v.value;
      const existing = entry.values.get(k) ?? { label, aliases: [] };
      if (r.alt && !existing.aliases!.includes(r.alt.value)) existing.aliases!.push(r.alt.value);
      entry.values.set(k, existing);
    }
    const ordered = candidates.filter((c) => byItem.has(c.id));
    if (!ordered.length)
      return {
        values: [],
        notFound: true,
        url: itemUrl(candidates[0].id),
        note: `no Wikidata item called "${opts.name}" has ${opts.prop}`,
      };
    const pick =
      (opts.year &&
        ordered.find((c) => [...byItem.get(c.id)!.years].some((y) => Math.abs(y - opts.year!) <= 1))) ||
      ordered[0];
    return {
      values: [...byItem.get(pick.id)!.values.values()],
      url: itemUrl(pick.id),
      subject: `${pick.label} (${pick.id})`,
    };
  }

  /** Items that have `prop` = `value` (and are of one of `types`): e.g. the element with symbol "Fe". */
  async itemsWith(opts: { prop: string; value: string; types?: string[]; numeric?: boolean }): Promise<Lookup> {
    const v = opts.numeric ? String(Number(opts.value)) : lit(opts.value);
    const typeFilter = opts.types?.length
      ? `?item wdt:P31 ?type . VALUES ?type { ${opts.types.map((t) => `wd:${t}`).join(' ')} }`
      : '';
    const query = `
SELECT DISTINCT ?item ?itemLabel ?alt WHERE {
  ?item wdt:${opts.prop} ?v . FILTER(${opts.numeric ? `?v = ${v}` : `STR(?v) = ${v}`})
  ${typeFilter}
  OPTIONAL { ?item rdfs:label ?itemLabel . FILTER(LANG(?itemLabel) = "en") }
  OPTIONAL { ?item skos:altLabel ?alt . FILTER(LANG(?alt) = "en") }
} LIMIT 200`;
    return groupItems(await this.sparql(query));
  }

  /** Actors credited as `character` (cast member P161 or voice actor P725 with "character role" P453) in `work`. */
  async castFor(character: string, work: string): Promise<Lookup> {
    const candidates = await this.search(work);
    if (!candidates.length) return { values: [], notFound: true, note: `no Wikidata item called "${work}"` };
    const query = `
SELECT ?item ?actor ?actorLabel ?alt ?roleName WHERE {
  VALUES ?item { ${candidates.map((c) => `wd:${c.id}`).join(' ')} }
  ?item p:P161|p:P725 ?st . ?st ps:P161|ps:P725 ?actor .
  { ?st pq:P453 ?role . ?role rdfs:label ?roleName . FILTER(LANG(?roleName) = "en") }
  UNION { ?st pq:P4633 ?roleName . }
  FILTER(CONTAINS(LCASE(STR(?roleName)), ${lit(character.toLowerCase())}))
  OPTIONAL { ?actor rdfs:label ?actorLabel . FILTER(LANG(?actorLabel) = "en") }
  OPTIONAL { ?actor skos:altLabel ?alt . FILTER(LANG(?alt) = "en") }
}`;
    const rows = await this.sparql(query);
    const first = candidates.find((c) => rows.some((r) => qid(r.item!.value) === c.id));
    if (!first) return { values: [], notFound: true, url: itemUrl(candidates[0].id), note: `no cast member credited as "${character}"` };
    const actors = new Map<string, SourceValue>();
    for (const r of rows.filter((x) => qid(x.item!.value) === first.id)) {
      const id = qid(r.actor!.value);
      const v = actors.get(id) ?? { label: r.actorLabel?.value ?? id, aliases: [] };
      if (r.alt && !v.aliases!.includes(r.alt.value)) v.aliases!.push(r.alt.value);
      actors.set(id, v);
    }
    return { values: [...actors.values()], url: itemUrl(first.id), subject: `${first.label} (${first.id})` };
  }

  /** Winners of an award in a year: people (or works) with "award received" = award, point in time in `years`. */
  async awardWinners(awardName: string, years: number[]): Promise<Lookup> {
    const awards = (await this.search(awardName, 3)).filter((a) => a.label.toLowerCase().includes(awardName.split(' ')[0].toLowerCase()));
    if (!awards.length) return { values: [], notFound: true, note: `no Wikidata item for the award "${awardName}"` };
    const award = awards[0];
    const query = `
SELECT DISTINCT ?item ?itemLabel ?alt WHERE {
  ?item p:P166 ?st . ?st ps:P166 wd:${award.id} ; pq:P585 ?t .
  FILTER(YEAR(?t) IN (${years.join(', ')}))
  OPTIONAL { ?item rdfs:label ?itemLabel . FILTER(LANG(?itemLabel) = "en") }
  OPTIONAL { ?item skos:altLabel ?alt . FILTER(LANG(?alt) = "en") }
} LIMIT 50`;
    const found = groupItems(await this.sparql(query));
    return { ...found, url: itemUrl(award.id), subject: `${award.label} ${years.join('/')}` };
  }
}

const formatLiteral = (value: string, datatype?: string) => {
  if (datatype?.endsWith('#dateTime')) return value.replace(/^\+?(-?\d+)-.*$/, '$1');
  if (datatype?.endsWith('#decimal') || datatype?.endsWith('#integer') || datatype?.endsWith('#double'))
    return String(Number(value));
  return value;
};

const groupItems = (rows: SparqlBinding[]): Lookup => {
  const items = new Map<string, SourceValue>();
  for (const r of rows) {
    const id = qid(r.item!.value);
    const v = items.get(id) ?? { label: r.itemLabel?.value ?? id, aliases: [] };
    if (r.alt && !v.aliases!.includes(r.alt.value)) v.aliases!.push(r.alt.value);
    items.set(id, v);
  }
  const first = [...items.keys()][0];
  return { values: [...items.values()], url: first ? itemUrl(first) : undefined };
};

/** Item ids used as type filters. */
export const TYPES = {
  country: ['Q6256', 'Q3624078', 'Q7275', 'Q15634554', 'Q1763527'], // country, sovereign state, state, state with limited recognition, constituent country
  element: ['Q11344'],
};
