/**
 * Wikidata: structured facts for almost everything (capitals, authors, directors, elements, awards ...).
 * Two steps per lookup: find candidate items by name (wbsearchentities, which knows other spellings), then read
 * the property from the first candidate that has it, with one SPARQL query. Statements with an end date or a
 * deprecated rank are left out, so "current" facts are current.
 */
import type { SourceClient } from '../http';
import { key } from '../text';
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

/** English name of ?<v> as ?<v>Label, falling back on the "mul" name; other names as ?alt. */
const labelOf = (v: string) => `
  OPTIONAL { ?${v} rdfs:label ?${v}En . FILTER(LANG(?${v}En) = "en") }
  OPTIONAL { ?${v} rdfs:label ?${v}Mul . FILTER(LANG(?${v}Mul) = "mul") }
  BIND(COALESCE(?${v}En, ?${v}Mul) AS ?${v}Label)
  OPTIONAL { ?${v} skos:altLabel ?alt . FILTER(LANG(?alt) IN ("en", "mul")) }`;

const yearOfDate = (v: string) => Number(v.slice(0, v.indexOf('-', 1)));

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

  /**
   * Items whose text matches `name` and that have `prop`, from Wikidata's full-text search. Finds the famous item
   * when the name search is crowded out by newer items with the same title. Best effort: never fails a lookup.
   */
  async searchWithProp(name: string, props: string[], limit = 10): Promise<Array<{ id: string; label: string }>> {
    const has = props.length === 1 ? `haswbstatement:${props[0]}` : `haswbstatement:${props.join('|')}`;
    const q = `${has} "${name.replace(/"/g, '')}"`;
    const url = `${API}?action=query&list=search&format=json&srnamespace=0&srlimit=${limit}&srsearch=${encodeURIComponent(q)}`;
    try {
      const res = await this.http.getJson<{ query?: { search?: Array<{ title: string }> } }>(url, { notFoundIsNull: true });
      return (res?.query?.search ?? []).filter((h) => /^Q\d+$/.test(h.title)).map((h) => ({ id: h.title, label: h.title }));
    } catch {
      return [];
    }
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
   * English names for items that have none in the query result. Wikidata now keeps many names of people and places
   * under the language "mul" (the same in every language) rather than "en"; this also fills any other gap.
   */
  async names(ids: string[]): Promise<Map<string, SourceValue>> {
    const out = new Map<string, SourceValue>();
    for (let i = 0; i < ids.length; i += 50) {
      const batch = ids.slice(i, i + 50);
      const url = `${API}?action=wbgetentities&format=json&props=labels|aliases&languages=en|mul&ids=${batch.join('|')}`;
      try {
        const res = await this.http.getJson<{
          entities?: Record<string, { labels?: Record<string, { value: string }>; aliases?: Record<string, Array<{ value: string }>> }>;
        }>(url, { notFoundIsNull: true });
        for (const [id, e] of Object.entries(res?.entities ?? {})) {
          const label = e.labels?.en?.value ?? e.labels?.mul?.value;
          if (!label) continue;
          out.set(id, { label, aliases: [...(e.aliases?.en ?? []), ...(e.aliases?.mul ?? [])].map((a) => a.value) });
        }
      } catch {
        /* the id stays as it is */
      }
    }
    return out;
  }

  /** Replaces bare item ids ("Q25191") left in values by their English names. */
  private async fillNames(values: SourceValue[]): Promise<SourceValue[]> {
    const missing = values.filter((v) => /^Q\d+$/.test(v.label)).map((v) => v.label);
    if (!missing.length) return values;
    const found = await this.names(missing);
    return values.map((v) => found.get(v.label) ?? v);
  }

  /**
   * The values of `prop` for the item called `name`.
   *  prop      one property, or several joined by "|" (e.g. "P58|P50": screenwriter or author)
   *  name      the item's name, or several names to try (e.g. "Eurovision Song Contest 1957", "1957 Eurovision ...")
   *  types     the item must be an instance of one of these (e.g. country)
   *  subclassOf the item must be an instance of a subclass of one of these (e.g. human settlement)
   *  within    the item must be in this country (P17), by English name
   *  year      prefer the item whose publication date / inception / start is this year (+/- 1)
   *  current   leave out statements that have ended (P582 end time)
   *  expand    'country': give the country of each value (a winning song's or team's country), as well as the value
   *
   * Many items share a name (a painting, a song and a novel called "The Kiss"). The candidates are narrowed to those
   * actually called `name` that have the property, then ranked by how well known they are (number of Wikipedia
   * articles); the best known is the answer and the rest are returned as alternatives.
   */
  async valuesOf(opts: {
    name: string | string[];
    prop: string;
    types?: string[];
    subclassOf?: string[];
    within?: string;
    year?: number;
    createdIn?: number;
    current?: boolean;
    timeSensitive?: boolean;
    expand?: 'country';
  }): Promise<Lookup> {
    const names = Array.isArray(opts.name) ? opts.name : [opts.name];
    const props = opts.prop.split('|');
    const pathP = props.map((p) => `p:${p}`).join('|');
    const pathPs = props.map((p) => `ps:${p}`).join('|');

    const seen = new Map<string, { id: string; label: string }>();
    for (const n of names) for (const c of await this.search(n, 20)) if (!seen.has(c.id)) seen.set(c.id, c);
    for (const n of names) for (const c of await this.searchWithProp(n, props)) if (!seen.has(c.id)) seen.set(c.id, c);
    const candidates = [...seen.values()];
    if (!candidates.length) return { values: [], notFound: true, note: `no Wikidata item called "${names[0]}"` };

    const ids = candidates.map((c) => `wd:${c.id}`).join(' ');
    const typeFilter = opts.types?.length
      ? `FILTER EXISTS { ?item wdt:P31 ?type . VALUES ?type { ${opts.types.map((t) => `wd:${t}`).join(' ')} } }`
      : '';
    const subclassFilter = opts.subclassOf?.length
      ? `FILTER EXISTS { ?item wdt:P31/wdt:P279* ?cls . VALUES ?cls { ${opts.subclassOf.map((t) => `wd:${t}`).join(' ')} } }`
      : '';
    const withinFilter = opts.within
      ? `FILTER EXISTS { ?item wdt:P17|wdt:P131 ?in . FILTER(?in != ?item) ?in rdfs:label|skos:altLabel ?inName . FILTER(LCASE(STR(?inName)) = ${lit(opts.within.toLowerCase())}) }`
      : '';
    const statement = `?item ${pathP} ?st . ?st ${pathPs} ?raw ; wikibase:rank ?rank .
  FILTER(?rank != wikibase:DeprecatedRank)
  ${opts.current ? 'FILTER NOT EXISTS { ?st pq:P582 ?end . FILTER(?end < NOW()) }' : ''}`;

    // 1. Which candidates have the property, what they are called, how well known they are, and their year.
    const infoRows = await this.sparql(
      `
SELECT ?item ?links ?name ?when WHERE {
  VALUES ?item { ${ids} }
  FILTER EXISTS { ${statement} }
  ${typeFilter}
  ${subclassFilter}
  ${withinFilter}
  ${opts.createdIn ? `FILTER EXISTS { ?item wdt:P571 ?created . FILTER(YEAR(?created) = ${opts.createdIn}) }` : ''}
  OPTIONAL { ?item wikibase:sitelinks ?links . }
  OPTIONAL { ?item rdfs:label|skos:altLabel ?name . FILTER(LANG(?name) IN ("en", "mul")) }
  ${opts.year ? 'OPTIONAL { ?item wdt:P577|wdt:P571|wdt:P580|wdt:P585 ?when . }' : ''}
}`,
      opts.timeSensitive,
    );
    const info = new Map<string, { links: number; names: Set<string>; years: Set<number> }>();
    for (const r of infoRows) {
      if (!r.item) continue;
      const id = qid(r.item.value);
      const e = info.get(id) ?? { links: 0, names: new Set<string>(), years: new Set<number>() };
      info.set(id, e);
      if (r.links) e.links = Math.max(e.links, Number(r.links.value) || 0);
      if (r.name) e.names.add(r.name.value);
      if (r.when) e.years.add(yearOfDate(r.when.value));
    }
    let eligible = candidates.filter((c) => info.has(c.id));
    if (!eligible.length)
      return { values: [], notFound: true, note: `no matching Wikidata item for "${names[0]}"${opts.createdIn ? ' in ' + opts.createdIn : ''} with ${opts.prop}` };

    // Only items really called this (label or other name), when there are any.
    const wanted = new Set(names.flatMap((n) => [key(n), key(n.replace(/\s*\([^)]*\)\s*$/, ''))]));
    const calledThis = eligible.filter((c) => [c.label, ...info.get(c.id)!.names].some((n) => wanted.has(key(n))));
    if (opts.createdIn && !calledThis.length)
      return { values: [], notFound: true, note: `no title match for "${names[0]}" in ${opts.createdIn}` };
    if (calledThis.length) eligible = calledThis;

    const links = (id: string) => info.get(id)!.links;
    const yearFits = (id: string) => !!opts.year && [...info.get(id)!.years].some((y) => Math.abs(y - opts.year!) <= 1);
    const order = new Map(candidates.map((c, i) => [c.id, i]));
    const ranked = [...eligible].sort(
      (a, b) => Number(yearFits(b.id)) - Number(yearFits(a.id)) || links(b.id) - links(a.id) || order.get(a.id)! - order.get(b.id)!,
    );
    const chosen = ranked.slice(0, 6);

    // 2. The values for the best-known items.
    const valueVar = opts.expand === 'country'
      ? `{ BIND(?raw AS ?value) } UNION { ?raw wdt:P1532|wdt:P17|wdt:P495|wdt:P27 ?value . } UNION { ?raw wdt:P175/wdt:P27 ?value . } UNION { ?st pq:P17|pq:P1532|pq:P27 ?value . }`
      : 'BIND(?raw AS ?value)';
    const rows = await this.sparql(
      `
SELECT ?item ?value ?valueLabel ?alt WHERE {
  VALUES ?item { ${chosen.map((c) => `wd:${c.id}`).join(' ')} }
  ${statement}
  ${valueVar}
  ${labelOf('value')}
}`,
      opts.timeSensitive,
    );
    const byItem = new Map<string, Map<string, SourceValue>>();
    for (const r of rows) {
      if (!r.item || !r.value) continue;
      const id = qid(r.item.value);
      const values = byItem.get(id) ?? new Map<string, SourceValue>();
      byItem.set(id, values);
      const v = r.value;
      const label = r.valueLabel?.value ?? (v.type === 'uri' ? qid(v.value) : formatLiteral(v.value, v.datatype));
      const existing = values.get(v.value) ?? { label, aliases: [] };
      if (r.alt && !existing.aliases!.includes(r.alt.value)) existing.aliases!.push(r.alt.value);
      values.set(v.value, existing);
    }
    const withValues = chosen.filter((c) => byItem.get(c.id)?.size);
    if (!withValues.length)
      return { values: [], notFound: true, url: itemUrl(chosen[0].id), note: `no Wikidata item called "${names[0]}" has ${opts.prop}` };

    const describeItem = (c: { id: string; label: string }) => {
      const label = /^Q\d+$/.test(c.label) ? [...info.get(c.id)!.names][0] ?? c.label : c.label;
      return `${label} (${c.id})`;
    };
    const [pick, ...others] = withValues;
    const top = Math.max(1, links(pick.id));
    return {
      values: await this.fillNames([...byItem.get(pick.id)!.values()]),
      url: itemUrl(pick.id),
      subject: describeItem(pick),
      alternatives: await Promise.all(
        others.map(async (c) => ({
          values: await this.fillNames([...byItem.get(c.id)!.values()]),
          url: itemUrl(c.id),
          subject: describeItem(c),
          weight: links(c.id) / top,
        })),
      ),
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
  ${labelOf('item')}
} LIMIT 200`;
    const found = groupItems(await this.sparql(query));
    return { ...found, values: await this.fillNames(found.values) };
  }

  /** Actors credited as `character` (cast member P161 or voice actor P725 with "character role" P453) in `work`. */
  async castFor(character: string, work: string, year?: number): Promise<Lookup> {
    const candidates = await this.search(work, 20);
    if (!candidates.length) return { values: [], notFound: true, note: `no Wikidata item called "${work}"` };
    const query = `
SELECT ?item ?actor ?actorLabel ?alt ?roleName WHERE {
  VALUES ?item { ${candidates.map((c) => `wd:${c.id}`).join(' ')} }
  ${year ? `FILTER EXISTS { ?item wdt:P577 ?released . FILTER(YEAR(?released) = ${year}) }` : ''}
  ?item p:P161|p:P725 ?st . ?st ps:P161|ps:P725 ?actor .
  { ?st pq:P453 ?role . ?role rdfs:label ?roleName . FILTER(LANG(?roleName) IN ("en", "mul")) }
  UNION { ?st pq:P4633 ?roleName . }
  FILTER(LCASE(STR(?roleName)) = ${lit(character.toLowerCase())})
  ${labelOf('actor')}
}`;
    const rows = await this.sparql(query);
    const first = candidates.find((c) => rows.some((r) => qid(r.item!.value) === c.id));
    if (!first) return { values: [], notFound: true, note: `no matching role credit for "${character}" in "${work}"${year ? ' (' + year + ')' : ''}` };
    const actors = new Map<string, SourceValue>();
    for (const r of rows.filter((x) => qid(x.item!.value) === first.id)) {
      const id = qid(r.actor!.value);
      const v = actors.get(id) ?? { label: r.actorLabel?.value ?? id, aliases: [] };
      if (r.alt && !v.aliases!.includes(r.alt.value)) v.aliases!.push(r.alt.value);
      actors.set(id, v);
    }
    return { values: await this.fillNames([...actors.values()]), url: itemUrl(first.id), subject: `${first.label} (${first.id})` };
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
  ${labelOf('item')}
} LIMIT 50`;
    const found = groupItems(await this.sparql(query));
    return { ...found, values: await this.fillNames(found.values), url: itemUrl(award.id), subject: `${award.label} ${years.join('/')}` };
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
  settlement: ['Q486972'], // human settlement (cities, towns, ports ...), matched through subclasses
};
