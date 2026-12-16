/**
 * The fact checker: recognises the claim a question makes, asks the sources in turn and decides.
 *
 *   Verified      a source agrees (the first one that agrees wins)
 *   Disputed      an authoritative source disagrees, or a wrong option is also right
 *   Unconfirmed   a source that may be incomplete does not list the answer
 *   NotFound      the sources have nothing on it
 *   Unsupported   no rule recognises the question
 *   ManualCheck   charts, UK racing ...: no open source, check by hand
 *   SourceError   the sources needed are down; nothing is concluded
 */
import { extractClaims, type Sources } from './claims';
import type { FactCheckConfig } from './config';
import { checkReference } from './sources/reference';
import { SourceClient } from './http';
import { Jolpica } from './sources/jolpica';
import { MusicBrainz } from './sources/musicbrainz';
import { Omdb } from './sources/omdb';
import { RestCountries } from './sources/restcountries';
import { Tmdb } from './sources/tmdb';
import { Wikidata } from './sources/wikidata';
import { describe, matches, tidyQuestion } from './text';
import { SourceUnavailable, type CheckInput, type CheckResult, type Claim, type FactStatus } from './types';

/** An item of the same name that is at least this well known (next to the best known) can confirm an answer. */
const ALTERNATIVE_WEIGHT = 0.2;

export interface CheckOutcome extends CheckResult {
  /** The correct answer was confirmed (even if a wrong option turned out to be right too). */
  answerVerified: boolean;
}

const RANK: Record<FactStatus, number> = {
  Verified: 0,
  Disputed: 1,
  Unconfirmed: 2,
  SourceError: 3,
  NotFound: 4,
  Unsupported: 5,
  ManualCheck: 6,
};

export class FactChecker {
  readonly clients: SourceClient[] = [];
  private readonly sources: Sources;
  private readonly timeSensitive: RegExp[];
  private readonly manual: RegExp[];
  private readonly manualSubCategories: Set<string>;

  constructor(
    readonly cfg: FactCheckConfig,
    fetchImpl: typeof fetch = globalThis.fetch,
  ) {
    const client = (name: string, key: keyof FactCheckConfig['sources']) => {
      const c = new SourceClient(name, cfg, cfg.sources[key].requestsPerSecond, fetchImpl);
      this.clients.push(c);
      return c;
    };
    const src = cfg.sources;
    const str = (x: unknown) => String(x);
    this.sources = {
      wikidata: src.wikidata.enabled ? new Wikidata(client('Wikidata', 'wikidata'), str(src.wikidata.sparqlUrl)) : undefined,
      musicbrainz: src.musicbrainz.enabled ? new MusicBrainz(client('MusicBrainz', 'musicbrainz'), str(src.musicbrainz.baseUrl)) : undefined,
      tmdb: src.tmdb.enabled && cfg.keys.tmdb ? new Tmdb(client('TMDb', 'tmdb'), str(src.tmdb.baseUrl), cfg.keys.tmdb) : undefined,
      omdb: src.omdb.enabled && cfg.keys.omdb ? new Omdb(client('OMDb', 'omdb'), str(src.omdb.baseUrl), cfg.keys.omdb) : undefined,
      restcountries: src.restcountries.enabled
        ? new RestCountries(client('REST Countries', 'restcountries'), str(src.restcountries.baseUrl), str(src.restcountries.keyedBaseUrl), cfg.keys.restcountries)
        : undefined,
      jolpica: src.jolpica.enabled ? new Jolpica(client('Jolpica F1', 'jolpica'), str(src.jolpica.baseUrl)) : undefined,
    };
    this.timeSensitive = cfg.timeSensitivePatterns.map((p) => new RegExp(p, 'i'));
    this.manual = cfg.manualCheckPatterns.map((p) => new RegExp(p, 'i'));
    this.manualSubCategories = new Set(cfg.manualCheckSubCategories.map((s) => s.toLowerCase()));
  }

  isTimeSensitive(input: CheckInput) {
    if (input.timeSensitiveOverride !== undefined && input.timeSensitiveOverride !== null) return input.timeSensitiveOverride;
    const q = tidyQuestion(input.question);
    // The physical quantity is not a request for a present-day fact.
    if (/^what is the si unit of electric current$/i.test(q)) return false;
    return this.timeSensitive.some((r) => r.test(q));
  }

  async check(input: CheckInput, referenceOnly = false): Promise<CheckOutcome> {
    const q = tidyQuestion(input.question);
    const sub = (input.subCategory ?? '').toLowerCase();
    let timeSensitive = this.isTimeSensitive(input);

    const manual = this.manual.find((r) => r.test(q));
    if (manual || this.manualSubCategories.has(sub) || [...this.manualSubCategories].some((m) => sub.endsWith(` - ${m}`))) {
      return {
        status: 'ManualCheck',
        checker: 'manual-check',
        source: 'None (no open source)',
        detail: manual ? `Matches "${manual.source}": check against the official site` : `Sub-category "${input.subCategory}" needs checking by hand`,
        timeSensitive,
        answerVerified: false,
      };
    }

    const fixed = !timeSensitive && checkReference(q, input);
    if (fixed) return fixed;
    if (referenceOnly) return { status: 'Unsupported', source: 'None', checker: 'none', timeSensitive, answerVerified: false };

    const { claims, recognised } = extractClaims(input, this.sources);
    if (!claims.length) {
      return {
        status: 'Unsupported',
        checker: recognised ? 'source-disabled' : 'none',
        source: 'None',
        detail: recognised ? 'The source for this kind of question is turned off or has no API key' : undefined,
        timeSensitive,
        answerVerified: false,
      };
    }
    timeSensitive = input.timeSensitiveOverride ?? (timeSensitive || claims.some((c) => c.timeSensitive));

    const outcomes: CheckOutcome[] = [];
    for (const claim of claims) {
      const o = await this.evaluate(claim, input, timeSensitive);
      if (o.answerVerified) return o;
      outcomes.push(o);
    }
    return outcomes.sort((a, b) => RANK[a.status] - RANK[b.status])[0];
  }

  private async evaluate(claim: Claim, input: CheckInput, timeSensitive: boolean): Promise<CheckOutcome> {
    const base = { checker: claim.checker, source: claim.source, timeSensitive };
    let lookup;
    try {
      lookup = await claim.lookup();
    } catch (err) {
      if (err instanceof SourceUnavailable) return { ...base, status: 'SourceError', detail: err.message, answerVerified: false };
      return { ...base, status: 'SourceError', detail: `Unexpected response: ${(err as Error).message}`, answerVerified: false };
    }
    const where = lookup.subject ? ` for ${lookup.subject}` : '';
    if (lookup.notFound || !lookup.values.length) {
      return { ...base, status: 'NotFound', sourceUrl: lookup.url, detail: lookup.note ?? `No data${where}`, answerVerified: false };
    }
    const says = describe(lookup.values);
    if (!matches(input.answer, lookup.values, claim.match)) {
      // Another item of the same name may be the one the question means ("The Kiss" by Rodin, not by Klimt).
      const alt = (lookup.alternatives ?? []).find((a) => matches(input.answer, a.values, claim.match));
      if (alt) {
        const known = alt.weight >= ALTERNATIVE_WEIGHT;
        return {
          ...base,
          status: known ? 'Verified' : 'Unconfirmed',
          sourceUrl: alt.url,
          sourceSays: describe(alt.values),
          detail: known
            ? `Matches ${alt.subject}; the best-known item of that name, ${lookup.subject}, gives ${says}`
            : `Only a little-known item of that name, ${alt.subject}, gives "${input.answer}"; the best-known, ${lookup.subject}, gives ${says}. Check the question names the right one.`,
          answerVerified: known,
        };
      }
      return {
        ...base,
        status: claim.onMismatch,
        sourceUrl: lookup.url,
        sourceSays: says,
        detail: `${claim.source}${where} gives ${says}, not "${input.answer}"`,
        answerVerified: false,
      };
    }
    // The answer is right. If only one answer can be right, no wrong option may match too.
    const strictMode = claim.match === 'loose' ? 'strict' : claim.match;
    const conflicts = claim.exclusive
      ? (input.wrongOptions ?? []).filter((o) => matches(o, lookup.values, strictMode, false))
      : [];
    if (conflicts.length) {
      return {
        ...base,
        status: 'Disputed',
        sourceUrl: lookup.url,
        sourceSays: says,
        detail: `The answer is right, but ${claim.source} also accepts the wrong option${conflicts.length > 1 ? 's' : ''} ${conflicts.map((c) => `"${c}"`).join(', ')}`,
        conflictingOptions: conflicts,
        answerVerified: true,
      };
    }
    return { ...base, status: 'Verified', sourceUrl: lookup.url, sourceSays: says, detail: lookup.note, answerVerified: true };
  }

  /** Requests, cache hits and failures per source, for the end-of-run summary. */
  summary() {
    return this.clients
      .filter((c) => c.stats.requests || c.stats.cacheHits)
      .map((c) => `${c.name}: ${c.stats.requests} requests, ${c.stats.cacheHits} cached, ${c.stats.failures} failed${c.isDown ? ' (down)' : ''}`);
  }
}

/** Runs `fn` over items with at most `n` at a time, keeping order. */
export const mapLimit = async <T, R>(items: T[], n: number, fn: (item: T, i: number) => Promise<R>): Promise<R[]> => {
  const out = new Array<R>(items.length);
  let next = 0;
  const worker = async () => {
    while (next < items.length) {
      const i = next++;
      out[i] = await fn(items[i], i);
    }
  };
  await Promise.all(Array.from({ length: Math.max(1, Math.min(n, items.length)) }, worker));
  return out;
};
