/**
 * Tests for the fact checker that need no network or database: answer matching, question recognition, the local
 * checks, and the engine against recorded source responses (fetch is replaced by a fake).
 *
 *   npm run factcheck:test
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { reviewFor, mythologyDecisions, mythologyName, reviewedMythology, reviewedMythologyCount, reviewedMythologyIds } from './category-decisions';
import { bodyDecisions, bodyName, pilotDecisions, reviewedBody, reviewedBodyCount, reviewedPilot } from './science-pilot';
import { reviewedScience, scienceHolds } from './science-decisions';
import { parseNouns, scienceCandidate, scienceFollowUp, sciencePilotSymbols, scienceSample, scienceSearch } from './science-search';
import { geographyHolds, reviewedGeography } from './geography-decisions';
import { geographyCandidate, geographyFollowUp, geographySearch } from './geography-search';
import { bookHolds, reviewedBooks } from './book-decisions';
import { bookCandidate, bookSearch } from './book-search';
import { loadBankQuestions } from './db';
import { reviewedTv, tvHolds, tvReferences } from './tv-decisions';
import { remainingTvReview, remainingTvHolds, remainingTvReferences } from './tv-remaining';
import { catalogue, showCredits, tvClient } from './tvmaze';
import { creditQueue, tvBatch, tvCandidate, tvSearch, type Credit, type Show } from './tv-search';
import { musicContext, musicHolds, reviewedMusic } from './music-decisions';
import { chartCredits, musicCandidate, musicSearch } from './music-search';
import { writeReport } from './report';
import { remainingFilmReview, remainingHolds, supportingLink } from './film-remaining';
import { filmSearch, filmCandidate, firstFilmReview, sampleFilmReview, sampleRemaining } from './film-search';
import { judge } from './build';
import { extractClaims } from './claims';
import { loadFactCheckConfig, type FactCheckConfig } from './config';
import { FactChecker } from './engine';
import { arithmetic, fitsMissingVowels, isAnagram } from './sources/local';
import { matches } from './text';
import type { CheckInput } from './types';

let passed = 0;
const tests: Array<[string, () => Promise<void> | void]> = [];
const test = (name: string, fn: () => Promise<void> | void) => tests.push([name, fn]);

const baseConfig = (): FactCheckConfig => {
  delete process.env.FACTCHECK_OFFLINE;
  const cfg = loadFactCheckConfig();
  cfg.cacheDir = fs.mkdtempSync(path.join(os.tmpdir(), 'fc-test-cache-'));
  cfg.retries = 1;
  cfg.offline = false;
  cfg.keys = {};
  for (const s of Object.values(cfg.sources)) s.requestsPerSecond = 1000;
  return cfg;
};

type Route = (url: URL) => unknown | Response;
/** A fake fetch: the first route whose test matches answers; anything else is a 404. */
const fakeFetch = (routes: Array<[RegExp, Route]>, log: string[] = []) =>
  (async (input: string | URL | Request) => {
    const url = new URL(String(input));
    log.push(url.toString());
    for (const [re, route] of routes) {
      if (re.test(url.toString())) {
        const body = route(url);
        if (body instanceof Response) return body;
        return new Response(JSON.stringify(body), { status: 200, headers: { 'content-type': 'application/json' } });
      }
    }
    return new Response('not found', { status: 404 });
  }) as typeof fetch;

const wbSearch = (hits: Record<string, Array<[string, string]>>): [RegExp, Route] => [
  /wbsearchentities/,
  (u) => ({ search: (hits[u.searchParams.get('search') ?? ''] ?? []).map(([id, label]) => ({ id, label })) }),
];

const uri = (id: string) => ({ type: 'uri', value: `http://www.wikidata.org/entity/${id}` });
const literal = (value: string) => ({ type: 'literal', value, 'xml:lang': 'en' });

/** SPARQL answers keyed by a property the query mentions. */
const sparql = (byProp: Record<string, object[]>): [RegExp, Route] => [
  /query\.wikidata\.org\/sparql/,
  (u) => {
    const q = u.searchParams.get('query') ?? '';
    const prop = Object.keys(byProp).find((p) => q.includes(p));
    return { results: { bindings: prop ? byProp[prop] : [] } };
  },
];

/* ---- Matching ------------------------------------------------------------------------------------ */
test('answer matching: initials, accents, "the", titles and loose surnames', () => {
  assert.ok(matches('J.K. Rowling', [{ label: 'J. K. Rowling' }], 'strict'));
  assert.ok(matches('Côte d’Ivoire', [{ label: "Cote d'Ivoire" }], 'strict'));
  assert.ok(matches('The Beatles', [{ label: 'Beatles' }], 'strict'));
  assert.ok(matches('Queen Elizabeth II', [{ label: 'Elizabeth II' }], 'strict'));
  assert.ok(matches('Russia (Siberia)', [{ label: 'Russia' }], 'strict'));
  assert.ok(matches('Red Bull Racing', [{ label: 'Red Bull' }], 'loose'));
  assert.ok(matches('Rowling', [{ label: 'J. K. Rowling' }], 'loose'));
  assert.ok(!matches('Kuwait', [{ label: 'Kuwait City' }], 'strict'));
  assert.ok(!matches('Paul McCartney', [{ label: 'John Lennon' }], 'loose'));
  assert.ok(matches('1818', [{ label: '1818-01-01' }], 'year'));
  assert.ok(matches('seven', [{ label: '7' }], 'number'));
  assert.ok(matches('Ivory Coast', [{ label: "Côte d'Ivoire", aliases: ['Ivory Coast'] }], 'strict'));
});

test('answer matching: country names, spellings, duos and teams (from the Dec 2026 bank report)', () => {
  assert.ok(matches('China', [{ label: "People's Republic of China" }], 'strict'));
  assert.ok(matches('Sri Jayawardenapura Kotte', [{ label: 'Sri Jayawardenepura Kotte' }], 'strict'));
  assert.ok(matches('Billie Eilish', [{ label: 'Billie Eillish' }], 'loose'));
  assert.ok(matches('East Caribbean Dollar', [{ label: 'Eastern Caribbean dollar' }], 'loose'));
  assert.ok(matches('Russian rouble', [{ label: 'Russian ruble' }], 'loose'));
  assert.ok(matches('Kwacha', [{ label: 'Zambian Kwacha' }], 'loose'));
  assert.ok(matches('Gilbert and Sullivan', [{ label: 'Arthur Sullivan' }], 'loose'));
  assert.ok(matches('Terry Pratchett and Neil Gaiman', [{ label: 'Neil Gaiman' }, { label: 'Terry Pratchett' }], 'loose'));
  assert.ok(matches('Mark Ronson ft. Bruno Mars', [{ label: 'Bruno Mars' }], 'loose'));
  assert.ok(matches('The Duffer Brothers', [{ label: 'Matt Duffer' }, { label: 'Ross Duffer' }], 'loose'));
  assert.ok(matches('English and French', [{ label: 'French' }, { label: 'English' }], 'strict'));
  assert.ok(!matches('English and German', [{ label: 'French' }, { label: 'English' }], 'strict'));
  assert.ok(matches('England', [{ label: 'United Kingdom' }], 'strict'));
  assert.ok(matches('West Germany', [{ label: "Germany men's national association football team" }], 'strict'));
  assert.ok(matches('Australia', [{ label: 'Australia national cricket team' }], 'strict'));
  // Not too broad.
  assert.ok(!matches('Gambia', [{ label: 'Zambia' }], 'strict'));
  assert.ok(!matches('Austria', [{ label: 'Australia' }], 'strict'));
  assert.ok(!matches('Slovakia', [{ label: 'Slovenia' }], 'strict'));
  assert.ok(!matches('Tarawa', [{ label: 'South Tarawa' }], 'strict'));
  // The check that a wrong option is not also right stays exact.
  assert.ok(!matches('England', [{ label: 'United Kingdom' }], 'strict', false));
  assert.ok(!matches('Billie Eillish', [{ label: 'Billie Eilish' }], 'strict', false));
});

/* ---- Local checks -------------------------------------------------------------------------------- */
test('arithmetic is worked out', () => {
  assert.equal(arithmetic('What is 19 × 25'), 475);
  assert.equal(arithmetic('What is 43 x 17'), 731);
  assert.equal(arithmetic('Multiply 43 by 17.'), 731);
  assert.equal(arithmetic('What is 144 ÷ 12'), 12);
  assert.equal(arithmetic('What is the square root of 81'), 9);
  assert.equal(arithmetic('What is 15% of 200'), 30);
  assert.equal(arithmetic('What is the capital of France'), null);
});

test('anagrams and missing vowels', () => {
  assert.ok(isAnagram('Mali', 'Lima'));
  assert.ok(!isAnagram('Peru', 'Pure gold'));
  assert.ok(fitsMissingVowels('NTHRLNDS', 'Netherlands'));
  assert.ok(fitsMissingVowels('VNT', 'Vanuatu'));
  assert.ok(!fitsMissingVowels('BLGR', 'Belgium'));
});

test('local checks decide without any source', async () => {
  const cfg = baseConfig();
  cfg.offline = true;
  const fc = new FactChecker(cfg, fakeFetch([]));
  assert.equal((await fc.check({ question: 'What is 19 × 25?', answer: '475' })).status, 'Verified');
  const wrong = await fc.check({ question: 'What is 19 × 25?', answer: '465' });
  assert.equal(wrong.status, 'Disputed');
  assert.match(wrong.detail!, /475/);
  const twoRight = await fc.check({ question: 'What is 6 × 7?', answer: '42', wrongOptions: ['41', '42.0'] });
  assert.equal(twoRight.status, 'Disputed');
  assert.deepEqual(twoRight.conflictingOptions, ['42.0']);
  assert.equal((await fc.check({ question: "Which country is an anagram of 'LIMA'?", answer: 'Mali' })).status, 'Verified');
  assert.equal((await fc.check({ question: 'Which country is this with its vowels removed: BLGR?', answer: 'Belgium' })).status, 'Disputed');
});

/* ---- Recognising questions ------------------------------------------------------------------------ */
test('real question wordings are recognised by the right rule', () => {
  const cfg = baseConfig();
  cfg.keys = { tmdb: 'k', omdb: 'k' };
  const fc = new FactChecker(cfg, fakeFetch([]));
  // reach into the engine's sources through a check-free path
  const sources = (fc as unknown as { sources: Parameters<typeof extractClaims>[1] }).sources;
  const first = (question: string, extra: Partial<CheckInput> = {}) =>
    extractClaims({ question, answer: 'x', ...extra }, sources).claims[0]?.checker ?? 'none';
  const cases: Array<[string, string, Partial<CheckInput>?]> = [
    ['What is the capital of Kuwait?', 'wikidata:capital'],
    ['What is the capital of Gombe, Nigeria?', 'wikidata:capital'],
    ['What currency is used in Dominica?', 'wikidata:currency'],
    ['What is the primary language spoken in Mongolia?', 'wikidata:language'],
    ['In which country is the city of Jeddah?', 'wikidata:country'],
    ['To which country does the island of Corsica belong?', 'wikidata:country'],
    ["From which country does the dish 'Sashimi' originate?", 'wikidata:origin'],
    ['What is the highest mountain in Malaysia, on Borneo?', 'wikidata:highest-point'],
    ['What is the chemical symbol for Gold?', 'wikidata:element-symbol'],
    ['Which element has the chemical symbol Y?', 'wikidata:element-by-symbol'],
    ['What is the atomic number of terbium?', 'wikidata:atomic-number'],
    ['Which element has the atomic number 24?', 'wikidata:element-by-number'],
    ["Who wrote 'Dracula'?", 'wikidata:author'],
    ["Name the author of 'Moby-Dick'?", 'wikidata:author'],
    ["Who wrote the play 'Hamlet'?", 'wikidata:author'],
    ['Who composed Finlandia?', 'wikidata:composer'],
    ["Which artist created the painting 'The Blue Boy'?", 'wikidata:creator'],
    ["Who directed the 1993 film 'Philadelphia'?", 'wikidata:director'],
    ["In which year was the film 'The Exorcist' first released?", 'wikidata:publication-year'],
    ["Name the year was 'Brave New World' published?", 'wikidata:publication-year'],
    ['Name the year did the Chernobyl disaster occur?', 'wikidata:event-year'],
    ['Name the birth year of Tom Cruise born?', 'wikidata:birth-year'],
    ['Name the scientist who discovered the neutron?', 'wikidata:discoverer'],
    ['Who plays Sarah Connor in The Terminator?', 'tmdb:cast'],
    ['Name the actor who plays Jack Dawson in Titanic?', 'tmdb:cast'],
    ['Which film won the Oscar for Best Picture at the 2009 Academy Awards ceremony?', 'wikidata:oscar'],
    ['Who won the Oscar for Best Actor at the 1993 Academy Awards ceremony?', 'wikidata:oscar'],
    ["Who won the men's Ballon d'Or in 1956?", 'wikidata:award'],
    ['Name the person who won the Cricket World Cup in 2011?', 'wikidata:award'],
    ["Who won the 1989 Formula One World Drivers' Championship?", 'jolpica:drivers-champion'],
    ["Which driver won the 2023 Formula 1 World Drivers' Championship?", 'jolpica:drivers-champion'],
    ["Which team won the 2023 Formula 1 Constructors' Championship?", 'jolpica:constructors-champion'],
    ["How many Formula 1 World Drivers' Championships did Michael Schumacher win??", 'jolpica:title-count'],
    ["Which artist or band had a 2011 hit with 'Set Fire to the Rain'?", 'musicbrainz:song'],
    ["Which artist or band released the album 'Purple Rain' in 1984?", 'musicbrainz:album'],
    ["Who sings 'Shake It Off'?", 'musicbrainz:song'],
    ["Who wrote 'Yesterday'?", 'musicbrainz:song', { category: 'Music' }],
    ['Which country won the Eurovision Song Contest in 1957?', 'wikidata:event-winner'],
    ['Which country won the 1954 FIFA World Cup?', 'wikidata:event-winner'],
    ['Which novel won the Pulitzer Prize in 2007?', 'wikidata:award'],
    ['In which country is the city of Venice?', 'wikidata:country'],
    ["Which song features the lyric 'Because I'm happy'?", 'none'],
    ['Who is the god of the sea in Greek mythology?', 'none'],
  ];
  for (const [q, want, extra] of cases) assert.equal(first(q, extra), want, q);
});

test('time-sensitive wording is detected', () => {
  const fc = new FactChecker(baseConfig(), fakeFetch([]));
  const ts = (question: string) => fc.isTimeSensitive({ question, answer: 'x' });
  assert.ok(ts('Who is the current Prime Minister of the UK?'));
  assert.ok(ts('Which driver holds the all-time record for most Formula 1 race wins?'));
  assert.ok(ts('How many Grand Slam titles has Novak Djokovic won?'));
  assert.ok(!ts('Who was the first President of the United States?'));
  assert.ok(!ts('Who was the King of France during the French Revolution?'));
  assert.ok(!ts('What is the capital of Kuwait?'));
  assert.equal(fc.isTimeSensitive({ question: 'What is the capital of Kuwait?', answer: 'x', timeSensitiveOverride: true }), true);
});

test('charts and UK racing go to a manual check', async () => {
  const fc = new FactChecker(baseConfig(), fakeFetch([]));
  assert.equal((await fc.check({ question: "Which artist had the UK Christmas number one in 1985?", answer: 'Shakin Stevens' })).status, 'ManualCheck');
  assert.equal((await fc.check({ question: 'Which horse won the 2019 Grand National?', answer: 'Tiger Roll' })).status, 'ManualCheck');
  assert.equal((await fc.check({ question: 'Who trained it?', answer: 'x', subCategory: 'Sport - Horse Racing' })).status, 'ManualCheck');
});

/* ---- Engine against recorded responses -------------------------------------------------------------- */
const capitalRoutes = () => [
  wbSearch({ Kuwait: [['Q817', 'Kuwait']], 'South Africa': [['Q258', 'South Africa']] }),
  sparql({
    P36: [
      { item: uri('Q817'), value: uri('Q35178'), valueLabel: literal('Kuwait City'), alt: literal('Al Kuwait') },
      { item: uri('Q258'), value: uri('Q3926'), valueLabel: literal('Pretoria') },
      { item: uri('Q258'), value: uri('Q5465'), valueLabel: literal('Cape Town') },
      { item: uri('Q258'), value: uri('Q37701'), valueLabel: literal('Bloemfontein') },
    ],
  }),
] as Array<[RegExp, Route]>;

test('Wikidata confirms, disputes, and catches a wrong option that is also right', async () => {
  const cfg = baseConfig();
  cfg.sources.restcountries.enabled = false;
  const fc = new FactChecker(cfg, fakeFetch(capitalRoutes()));
  // The fake SPARQL returns every row; the engine keeps the rows of the item the search found.
  const ok = await fc.check({ question: 'What is the capital of Kuwait?', answer: 'Kuwait City', wrongOptions: ['Doha', 'Manama'] });
  assert.equal(ok.status, 'Verified', ok.detail);
  assert.equal(ok.source, 'Wikidata');
  assert.match(ok.sourceUrl!, /Q817/);
  const bad = await fc.check({ question: 'What is the capital of Kuwait?', answer: 'Jahra' });
  assert.equal(bad.status, 'Disputed');
  assert.equal(bad.sourceSays, 'Kuwait City');
  const clash = await fc.check({ question: 'What is the capital of South Africa?', answer: 'Pretoria', wrongOptions: ['Cape Town', 'Durban'] });
  assert.equal(clash.status, 'Disputed');
  assert.equal(clash.answerVerified, true);
  assert.deepEqual(clash.conflictingOptions, ['Cape Town']);
});

test('a second source can confirm what the first could not', async () => {
  const cfg = baseConfig();
  const fc = new FactChecker(
    cfg,
    fakeFetch([
      wbSearch({}),
      [/restcountries\.com\/v3\.1\/name\/Narnia/, () => [{ name: { common: 'Narnia', official: 'Kingdom of Narnia' }, capital: ['Cair Paravel'] }]],
    ]),
  );
  const r = await fc.check({ question: 'What is the capital of Narnia?', answer: 'Cair Paravel' });
  assert.equal(r.status, 'Verified');
  assert.equal(r.source, 'REST Countries');
});

test('an unreachable source gives SourceError, retries, then stops asking (circuit breaker)', async () => {
  const cfg = baseConfig();
  cfg.circuitBreakerFailures = 2;
  cfg.sources.restcountries.enabled = false;
  const log: string[] = [];
  const fc = new FactChecker(cfg, fakeFetch([[/wikidata/, () => new Response('busy', { status: 503 })]], log));
  const r1 = await fc.check({ question: 'What is the capital of Kuwait?', answer: 'Kuwait City' });
  assert.equal(r1.status, 'SourceError');
  assert.equal(log.length, 2, 'one try plus one retry');
  await fc.check({ question: 'What is the capital of Peru?', answer: 'Lima' });
  const before = log.length;
  const r3 = await fc.check({ question: 'What is the capital of Chile?', answer: 'Santiago' });
  assert.equal(r3.status, 'SourceError');
  assert.equal(log.length, before, 'no more requests once the source is marked down');
  assert.match(r3.detail!, /failed repeatedly/);
});

test('answers are cached on disk, and API keys stay out of the cache', async () => {
  const cfg = baseConfig();
  cfg.sources.restcountries.enabled = false;
  const log: string[] = [];
  const routes = capitalRoutes();
  await new FactChecker(cfg, fakeFetch(routes, log)).check({ question: 'What is the capital of Kuwait?', answer: 'Kuwait City' });
  const n = log.length;
  const again = await new FactChecker(cfg, fakeFetch(routes, log)).check({ question: 'What is the capital of Kuwait?', answer: 'Kuwait City' });
  assert.equal(again.status, 'Verified');
  assert.equal(log.length, n, 'second run served from the cache');

  cfg.keys.omdb = 'SECRET-KEY-123';
  await new FactChecker(cfg, fakeFetch([[/omdbapi/, () => ({ Response: 'True', Title: 'Philadelphia', Year: '1993', Director: 'Jonathan Demme' })]]))
    .check({ question: "Who directed the 1993 film 'Philadelphia'?", answer: 'Jonathan Demme' });
  const files = fs.readdirSync(cfg.cacheDir, { recursive: true }).map(String).filter((f) => f.endsWith('.json'));
  for (const f of files) assert.ok(!fs.readFileSync(path.join(cfg.cacheDir, f), 'utf8').includes('SECRET-KEY-123'), f);
});

test('Jolpica: champions and title counts', async () => {
  const standings = (season: string, given: string, family: string) => ({
    season,
    DriverStandings: [{ Driver: { driverId: family.toLowerCase(), givenName: given, familyName: family } }],
  });
  const fc = new FactChecker(
    baseConfig(),
    fakeFetch([
      [/\/1989\/driverstandings\/1\.json/, () => ({ MRData: { StandingsTable: { StandingsLists: [standings('1989', 'Alain', 'Prost')] } } })],
      [/\/f1\/driverstandings\/1\.json/, () => ({ MRData: { StandingsTable: { StandingsLists: [
        standings('1994', 'Michael', 'Schumacher'), standings('1995', 'Michael', 'Schumacher'), standings('1996', 'Damon', 'Hill'),
      ] } } })],
    ]),
  );
  assert.equal((await fc.check({ question: "Who won the 1989 Formula One World Drivers' Championship?", answer: 'Alain Prost' })).status, 'Verified');
  assert.equal((await fc.check({ question: "Who won the 1989 Formula One World Drivers' Championship?", answer: 'Ayrton Senna' })).status, 'Disputed');
  const count = await fc.check({ question: "How many Formula 1 World Drivers' Championships did Michael Schumacher win?", answer: '7' });
  assert.equal(count.status, 'Disputed', 'the fake data only has two');
  assert.equal(count.timeSensitive, true);
});

test('MusicBrainz can confirm an artist but never disputes one', async () => {
  const fc = new FactChecker(
    baseConfig(),
    fakeFetch([
      [/musicbrainz\.org\/ws\/2\/recording/, () => ({ recordings: [
        { title: 'Set Fire to the Rain', score: 100, 'first-release-date': '2011-01-24', 'artist-credit': [{ name: 'Adele', artist: { name: 'Adele' } }] },
        { title: 'Set Fire to the Rain', score: 100, 'first-release-date': '2013-05-01', 'artist-credit': [{ name: 'A Cover Band', artist: { name: 'A Cover Band' } }] },
      ] })],
      wbSearch({}),
    ]),
  );
  assert.equal((await fc.check({ question: "Which artist or band had a 2011 hit with 'Set Fire to the Rain'?", answer: 'Adele' })).status, 'Verified');
  const other = await fc.check({ question: "Which artist or band had a 2011 hit with 'Set Fire to the Rain'?", answer: 'Duffy' });
  assert.equal(other.status, 'Unconfirmed');
  assert.match(other.sourceSays!, /^Adele/);
});

test('TMDb: who plays a character', async () => {
  const cfg = baseConfig();
  cfg.keys.tmdb = 'k';
  const fc = new FactChecker(
    cfg,
    fakeFetch([
      [/search\/movie/, () => ({ results: [{ id: 218, title: 'The Terminator', release_date: '1984-10-26' }] })],
      [/movie\/218\/credits/, () => ({ cast: [{ name: 'Arnold Schwarzenegger', character: 'The Terminator' }, { name: 'Linda Hamilton', character: 'Sarah Connor' }] })],
    ]),
  );
  assert.equal((await fc.check({ question: 'Who plays Sarah Connor in The Terminator?', answer: 'Linda Hamilton' })).status, 'Verified');
});

/** A fake Wikidata with real-world crowding: several items per name, some famous, some not. */
const wikidataWorld = (items: Record<string, { name: string; links: number; values: Array<[string, string?]>; prop: string }>, names: Record<string, [string, string?]> = {}) => {
  const byName: Record<string, Array<[string, string]>> = {};
  for (const [id, it] of Object.entries(items)) (byName[it.name] ??= []).push([id, it.name]);
  // The search lists the little-known items first, as it did for "The Kiss".
  for (const list of Object.values(byName)) list.sort((a, b) => items[a[0]].links - items[b[0]].links);
  return [
    wbSearch(byName),
    [/wbgetentities/, (u: URL) => ({
      entities: Object.fromEntries((u.searchParams.get('ids') ?? '').split('|').filter((id) => names[id]).map((id) => [id, { labels: { mul: { value: names[id][0] } } }])),
    })],
    [/query\.wikidata\.org\/sparql/, (u: URL) => {
      const q = u.searchParams.get('query') ?? '';
      const ids = [...(q.match(/VALUES \?item \{([^}]*)\}/)?.[1] ?? '').matchAll(/wd:(Q\d+)/g)].map((m) => m[1]);
      const hits = ids.filter((id) => items[id] && q.includes(`p:${items[id].prop}`));
      if (q.includes('wikibase:sitelinks'))
        return { results: { bindings: hits.map((id) => ({ item: uri(id), links: { type: 'literal', value: String(items[id].links) }, name: literal(items[id].name) })) } };
      return { results: { bindings: hits.flatMap((id) => items[id].values.map(([v, label]) => ({ item: uri(id), value: uri(v), ...(label ? { valueLabel: literal(label) } : {}) }))) } };
    }],
  ] as Array<[RegExp, Route]>;
};

const show = (id: number, name: string, summary = ''): Show => ({
  id, name, summary, premiered: '1991-01-01', ended: '1995-01-01', url: 'https://www.tvmaze.com/shows/' + id + '/example',
});
const cast: Credit[] = [
  { type: 'Cast', person: 'Eve Green', role: 'Dr. Kit Adams' },
  { type: 'Cast', person: 'Amy Gold', role: 'Anna Lane' },
  { type: 'Creator', person: 'Ben Lee', role: 'Creator' },
];

test('TV approvals reject unrelated, incomplete and substitute reports of the same length', () => {
  for (const report of [{}, { rows: [] }, { rows: Array.from({ length: 715 }, (_, id) => ({ id })) }])
    assert.throws(() => reviewedTv(JSON.stringify(report)), /tv-review/);
  const held = tvHolds();
  assert.equal(held.size, 42);
  assert.ok([...held].every(([n, reason]) => n > 0 && n <= 715 && reason.trim()));
  assert.match(held.get(150)!, /remake/);
  assert.match(held.get(496)!, /another series/);
  assert.equal(held.has(107), false);
  held.clear();
  assert.equal(tvHolds().size, 42);
});

test('remaining TV approvals reject replacement reports and keep their own exclusions', () => {
  for (const length of [0, 136, 137, 715]) {
    const report = JSON.stringify({ rows: Array.from({ length }, (_, id) => ({ id })) });
    assert.throws(() => remainingTvReview(report), /tv-remaining/);
  }
  const held = remainingTvHolds();
  assert.equal(held.size, 13);
  assert.ok([...held].every(([n, reason]) => n > 0 && n <= 137 && reason.trim()));
  assert.match(held.get(12)!, /Thomas Tales/);
  assert.match(held.get(80)!, /2022 drama/);
  assert.match(held.get(129)!, /acquitted/);
  assert.equal(held.has(6), false);
  held.clear();
  assert.equal(remainingTvHolds().size, 13);
  assert.equal(tvHolds().size, 42);
});

test('remaining TV references cover every row including the two portrayals of Josie', () => {
  for (let n = 1; n <= 137; n++) {
    const urls = remainingTvReferences(n);
    assert.ok(urls.length && urls.every((url) => url.startsWith('https://en.wikipedia.org/wiki/')));
  }
  assert.match(remainingTvReferences(80)[0], /Fresh_Prince/);
  assert.equal(remainingTvReferences(98).length, 2);
  assert.deepEqual(remainingTvReferences(138), []);
});

test('TV references preserve evidence for approvals and exclusions', () => {
  assert.ok(tvReferences(107).includes('https://en.wikipedia.org/wiki/Sidney_Sheldon'));
  assert.equal(tvReferences(616).length, 2);
  assert.equal(tvReferences(439).length, 2);
  assert.deepEqual(tvReferences(0), []);
});

test('TV titles need evidence and reject contradictory roles, options, remakes and dates', () => {
  const shows = [show(1, 'Harbour Road'), show(2, 'Old Street')];
  const search = tvSearch(shows);
  const input = { question: 'Which sitcom starred Eve Green as Kit Adams?', answer: 'Harbour Road' };
  const plan = search(input)!;
  const credits = new Map([[1, cast]]);
  assert.deepEqual(creditQueue([plan, plan]), [1]);
  assert.equal(tvCandidate(plan, new Map()), undefined);
  assert.equal(tvCandidate(plan, credits)?.credits[0].person, 'Eve Green');
  assert.equal(tvCandidate(search({ ...input, question: 'Which show features Dr. Kit Adams?' })!, credits)?.show, input.answer);
  assert.equal(tvCandidate(search({ ...input, question: 'Which drama starred Amy Gold as Kit Adams?' })!, credits), undefined);
  assert.equal(search({ ...input, wrongOptions: ['The Harbour Road'] }), undefined);
  const rival = search({ ...input, wrongOptions: ['Old Street'] })!;
  assert.equal(tvCandidate(rival, credits), undefined);
  credits.set(2, cast);
  assert.equal(tvCandidate(rival, credits), undefined);
  const remake = tvSearch([shows[0], show(2, input.answer)]);
  assert.equal(tvCandidate(remake(input)!, credits), undefined);
  for (const question of ['Which show never featured Eve Green?', 'Which 2004 sitcom starred Eve Green?',
    'Which series ended in 1993 with Eve Green?', 'Which series starred Eve Green in Harbour Road?'])
    assert.equal(search({ ...input, question }), undefined);
});

test('TV person questions require a named programme and an unambiguous role or creator', () => {
  const search = tvSearch([show(1, 'Harbour Road')]);
  const input = { question: 'Who played Kit Adams in Harbour Road?', answer: 'Eve Green' };
  const credits = new Map([[1, cast]]);
  assert.equal(tvCandidate(search(input)!, credits)?.kind, 'Actor');
  assert.equal(tvCandidate(search({ ...input, answer: 'Amy Gold' })!, credits), undefined);
  assert.equal(tvCandidate(search({ question: 'Who created Harbour Road?', answer: 'Ben Lee' })!, credits)?.kind, 'Creator');
  assert.equal(search({ ...input, question: 'Who played Kit Adams?' }), undefined);
  credits.set(1, [...cast, { ...cast[0], person: 'Amy Gold' }]);
  assert.equal(tvCandidate(search(input)!, credits), undefined);
});

test('TV summaries compete independently of the answer and reject tied descriptions', () => {
  const words = 'Dolphins patrol emerald reefs protecting coral';
  const shows = [show(1, 'Harbour Road', words), ...Array.from({ length: 30 }, (_, i) => show(i + 2, 'Show ' + i))];
  const input = { question: 'Which cartoon features dolphins protecting coral reefs on emerald patrol?', answer: 'Harbour Road' };
  const search = tvSearch(shows);
  assert.equal(tvCandidate(search(input)!, new Map())?.matched.length, 6);
  assert.equal(tvCandidate(search({ ...input, answer: 'Show 1' })!, new Map()), undefined);
  shows.push(show(50, 'Other Title', words));
  assert.equal(tvCandidate(tvSearch(shows)(input)!, new Map()), undefined);
});

test('TV episode clues must match the listed episode and the closing year', () => {
  const input = { question: 'Which sitcom ended in 1995 with Farewell, Old Friends?', answer: 'Harbour Road' };
  const programme = { ...show(1, input.answer), lastEpisode: 'Farewell, Old Friends' };
  const search = tvSearch([programme]);
  assert.equal(tvCandidate(search(input)!, new Map())?.episode, programme.lastEpisode);
  assert.equal(search({ ...input, question: input.question.replace('1995', '1994') }), undefined);
  assert.equal(tvCandidate(search({ ...input, question: input.question.replace('Old', 'Dear') })!, new Map()), undefined);
});

test('TV continuation retains the original 317 programmes before and after approval and checks rival options', () => {
  const search = tvSearch(Array.from({ length: 917 }, (_, i) => show(i + 1, 'Station ' + (i + 1))));
  const question = (id: number, number: number) => ({
    id, question: 'Which sitcom starred Eve Green?', answer: 'Station ' + number, wrongOptions: [] as string[],
  });
  const previous = Array.from({ length: 715 }, (_, i) => question(i + 1, 917));
  const fresh = Array.from({ length: 1280 }, (_, i) => question(1000 + i, i < 916 ? i + 1 : 0));
  fresh[916] = { ...question(1916, 600), question: 'Which sitcom starred eve green?', wrongOptions: ['Station 917'] };
  const all = [...previous, ...fresh];
  const first = tvBatch(all, search);
  assert.equal(first.deferred, 317);
  assert.equal(first.ids[0], 917);
  for (const current of [all, [...previous.slice(0, 42), ...fresh], fresh]) {
    const next = tvBatch(current, search, previous);
    assert.deepEqual(next.priorIds, first.ids);
    assert.deepEqual(next.ids, Array.from({ length: 317 }, (_, i) => i + 600));
    assert.equal(next.deferred, 0);
    assert.equal(next.plans.length, 318);
    assert.ok(next.plans.every((p) => Number(p.input.id) >= 1000));
    const rival = next.plans.find((p) => p.input.id === 1916)!;
    assert.equal(tvCandidate(rival, new Map([[600, cast], [917, cast]])), undefined);
    assert.equal(tvCandidate(rival, new Map([[600, cast], [917, []]]))?.id, 1916);
  }
  assert.throws(() => tvBatch(fresh.slice(1), search, previous), /Cannot reconstruct/);
});

test('TVmaze uses numeric IDs, reads short pages until 404 and caches credits', async () => {
  const log: string[] = [];
  const cfg = baseConfig();
  const client = tvClient(cfg, fakeFetch([
    [/shows\?page=0$/, () => [show(1, 'Harbour Road', '<p>Coast &amp; bay</p>')]],
    [/shows\/1\?/, () => ({ id: 1, _embedded: {
      cast: [{ person: { name: 'Eve Green' }, character: { name: 'Kit Adams' } }],
      crew: [{ person: { name: 'Ben Lee' }, type: 'Creator' }, { person: { name: 'Amy Gold' }, type: 'Editor' }],
    } })],
  ], log));
  const shows = await catalogue(client);
  assert.equal(shows[0].summary, 'Coast & bay');
  const result = await showCredits(client, shows[0].id);
  assert.deepEqual(result.map((c) => c.person), ['Eve Green', 'Ben Lee']);
  assert.deepEqual(await showCredits(client, 1), result);
  await assert.rejects(showCredits(client, NaN), /Invalid TVmaze ID/);
  assert.deepEqual(log, ['https://api.tvmaze.com/shows?page=0', 'https://api.tvmaze.com/shows?page=1',
    'https://api.tvmaze.com/shows/1?embed[]=cast&embed[]=crew']);
  assert.equal(client.stats.cacheHits, 1);
});

test('TV continuation excludes later premieres and refuses an inconsistent cached index', async () => {
  const cfg = baseConfig();
  const shows = [show(1, 'Old'), { ...show(2, 'New'), premiered: '2011-01-01' }, show(3, 'Original')];
  await catalogue(tvClient(cfg, fakeFetch([[/page=0$/, () => shows]])));
  const snapshot = tvClient({ ...cfg, offline: true }, fakeFetch([]));
  assert.deepEqual((await catalogue(snapshot, 2)).map((s) => s.id), [1, 3]);
  await assert.rejects(catalogue(snapshot, 1), /differs/);
  await assert.rejects(catalogue(snapshot, 4), /differs/);
  assert.equal(snapshot.stats.requests, 0);
});

test('TVmaze stops on a long rate limit or a missing first page', async () => {
  const client = tvClient(baseConfig(), fakeFetch([[/shows/, () =>
    new Response('', { status: 429, headers: { 'Retry-After': '120' } })]]));
  await assert.rejects(catalogue(client), /429.*Retry-After/);
  assert.equal(client.stats.requests, 1);
  await assert.rejects(catalogue(tvClient(baseConfig(), fakeFetch([]))), /Invalid TVmaze page 0/);
});

test('music approvals reject substitute exports, including a different 986-row report', () => {
  for (const report of [{}, { rows: [] }, { rows: Array.from({ length: 986 }, (_, id) => ({ id })) }])
    assert.throws(() => reviewedMusic(JSON.stringify(report)), /music-review/);
  const held = musicHolds();
  assert.equal(held.size, 88);
  assert.ok([...held].every(([n, reason]) => n > 0 && n <= 986 && reason.trim()));
  assert.match(held.get(271)!, /1987 remix/);
  assert.match(held.get(288)!, /film vocalist/);
  assert.equal(held.has(1), false);
  held.clear();
  assert.equal(musicHolds().size, 88);
});

test('music context separates supporting weeks from disputed weekly positions', () => {
  assert.ok(musicContext(889).supportingUrls.includes('https://www.billboard.com/charts/hot-100/1983-01-15/'));
  assert.match(musicContext(838).chartNote!, /Ignore the weekly rank/);
  assert.equal(musicContext(1).chartNote, undefined);
  assert.match(musicContext(1).supportingUrls[0], /Billie_Eilish/);
});

test('music archive handles quoted commas, repeated weeks, year boundaries and missing credits', () => {
  const csv = [
    'chart_week,current_week,title,performer,last_week,peak_pos,wks_on_chart,wks_at_no1',
    '1999-12-18,8,"Stay, Please",Aria,1,1,4,NA',
    '1999-12-11,8,"Stay, Please",Aria,1,1,3,NA',
    '1999-12-04,20,"Stay, Please",Aria,1,1,2,NA',
    '2000-01-01,13,"Stay, Please",Aria,1,1,6,NA',
    '2000-01-01,1,Other One,NA,1,1,6,NA',
    '2000-01-01,101,Other One,Aria,1,1,6,NA',
  ].join('\r\n');
  const entries = [...chartCredits('hot-100', csv)];
  assert.deepEqual(entries.map((c) => [c.title, c.week, c.rank]), [
    ['Stay, Please', '1999-12-11', 8], ['Stay, Please', '2000-01-01', 13],
  ]);
});

test('music review distinguishes charts, flags covers, and rejects an alternate correct option', () => {
  const song = { chart: 'hot-100' as const, title: 'Silver Sky', performer: 'The Pines', week: '1981-05-09', rank: 8 };
  const cover = { ...song, performer: 'Rae Blue', week: '1988-08-06' };
  const album = { ...song, chart: 'billboard-200' as const, performer: 'Jo Stone' };
  const search = musicSearch([song, cover, album]);
  const input = { question: 'Which artist recorded the song “Silver Sky”?', answer: 'The Pines' };
  const row = musicCandidate(input, search)!;
  assert.equal(row.otherCredits, true);
  assert.equal(row.sources[0].url, 'https://www.billboard.com/charts/hot-100/1981-05-09/');
  assert.equal(musicCandidate({ ...input, wrongOptions: ['Rae Blue'] }, search), undefined);
  assert.equal(musicCandidate({ ...input, answer: 'Jo Stone' }, search), undefined);
  assert.equal(musicCandidate({ question: 'Who sang Silver Sky?', answer: 'Jo Stone' }, search), undefined);
  assert.equal(musicCandidate({ ...input, question: 'Who released the album Silver Sky?', answer: 'Jo Stone' }, search)?.kind, 'Artist');
  assert.equal(musicCandidate({ ...input, question: 'Who had a 1988 hit with Silver Sky?' }, search), undefined);
  assert.equal(musicCandidate({ ...input, question: 'Who had a 1981 hit with Silver Sky?' }, search)?.otherCredits, false);
  assert.equal(musicCandidate({ question: 'Which 1981 song by The Pines was a hit?', answer: 'Silver Sky' }, search)?.kind, 'Title');
  assert.equal(musicCandidate({ question: 'Which 1981 song by The Pines was a hit?', answer: 'Silver' }, search), undefined);
  for (const q of ['Who wrote Silver Sky?', 'Who never recorded Silver Sky?', 'Who had a UK number one with Silver Sky?',
    'Who recorded Silver Sky in 1981 and 1988?', 'Who sang Sky?', 'Which song followed Silver Sky?'])
    assert.equal(search(q), undefined);
});

test('music preview preserves collaborations and requires a named partner to split a credit', () => {
  const track = { chart: 'hot-100' as const, title: 'Never Lose Hope', performer: 'Alex Lee Featuring MJ', week: '2008-03-08', rank: 3 };
  const search = musicSearch([track]);
  const input = { question: 'Which singer recorded Never Lose Hope with MJ?', answer: 'Alex Lee' };
  assert.equal(musicCandidate(input, search)?.sources[0].performer, track.performer);
  assert.equal(musicCandidate({ ...input, question: 'Who sang Never Lose Hope?' }, search), undefined);
  assert.equal(musicCandidate({ ...input, answer: 'Alex' }, search), undefined);
});

test('book approvals reject replacement exports and protect the reviewed exclusions', () => {
  for (const report of [{}, { rows: [] }, { rows: Array.from({ length: 995 }, (_, id) => ({ id })) }])
    assert.throws(() => reviewedBooks(JSON.stringify(report)), /book-review/);
  const held = bookHolds();
  assert.ok([...held].every(([n, reason]) => n > 0 && n <= 995 && reason.trim()));
  assert.match(held.get(230)!, /Lennie/);
  assert.match(held.get(667)!, /London/);
  assert.equal(held.has(1), false);
  held.clear();
  assert.ok(bookHolds().has(667));
});

test('Science approvals require the reviewed report and preserve the 36 exclusions', () => {
  for (const count of [0, 401, 402, 403]) {
    const rows = Array.from({ length: count }, (_, id) => ({ id, question: 'Other clue', answer: 'Other' }));
    assert.throws(() => reviewedScience(JSON.stringify({ rows })), /original 402/);
  }
  const holds = scienceHolds();
  assert.ok([...holds].every(([i, reason]) => i >= 1 && i <= 402 && reason.length > 0));
  assert.match(holds.get(169)!, /asterism/);
  assert.match(holds.get(338)!, /Smiljan/);
  holds.clear();
  assert.equal(scienceHolds().size, 36);
});

test('Science follow-up accepts only the original element report, never a sample or substitute', () => {
  for (const count of [0, 36, 37, 38, 402]) {
    const rows = Array.from({ length: count }, (_, id) => ({ id, question: 'Other clue', answer: 'Other' }));
    assert.throws(() => reviewedScience(JSON.stringify({ rows }), true), /original 37/);
    assert.throws(() => reviewedScience(JSON.stringify({ sample: rows }), true), /original 37/);
  }
});

test('Human Body requires the reviewed 250 questions and preserves exclusions and sources', () => {
  for (const count of [0, 150, 249, 250, 251]) {
    const humanBody = Array.from({ length: count }, (_, id) => ({ id, question: 'Unrelated' }));
    assert.throws(() => reviewedBody(JSON.stringify({ humanBody, elements: [] })), /original 250/);
  }
  const checks = bodyDecisions();
  assert.equal(checks.filter(d => d.recommendation === 'Approve').length, 185);
  assert.equal(checks.filter(d => d.recommendation === 'Hold').length, 65);
  assert.match(checks[91].reason!, /ovalbumin/);
  for (const row of checks) {
    if (row.recommendation === 'Hold') assert.ok(row.reason && !row.links.length);
    else assert.ok(row.links.length && row.links.every(link => new URL(link).protocol === 'https:'));
  }
});

test('Second Human Body review keeps separate decisions and rejects unreviewed batches', () => {
  assert.equal(bodyName(1), 'body');
  assert.equal(bodyName(2), 'body-2');
  assert.throws(() => bodyDecisions(reviewedBodyCount + 1), /No decisions/);
  const humanBody = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Another question' }));
  assert.throws(() => reviewedBody(JSON.stringify({ humanBody, elements: [] }), 2), /science-body-2/);
  const checks = bodyDecisions(2);
  assert.equal(checks.filter(d => d.recommendation === 'Approve').length, 159);
  assert.equal(checks.filter(d => d.recommendation === 'Hold').length, 91);
  assert.match(checks[55].reason!, /1986/);
  for (const row of checks) {
    if (row.recommendation === 'Hold') assert.ok(row.reason && !row.links.length);
    else assert.ok(row.links.length && row.links.every(link => new URL(link).protocol === 'https:'));
  }
});

test('Third Human Body review checks the export and keeps repeated facts on hold', () => {
  assert.equal(bodyName(3), 'body-3');
  const humanBody = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Another question' }));
  assert.throws(() => reviewedBody(JSON.stringify({ humanBody, elements: [] }), 3), /science-body-3/);
  const rows = bodyDecisions(3);
  assert.equal(rows.filter(r => r.recommendation === 'Approve').length, 141);
  assert.equal(rows.filter(r => r.recommendation === 'Hold').length, 109);
  assert.match(rows[0].reason!, /kidney filtration/);
  assert.match(rows[72].reason!, /danger sign/);
  assert.equal(rows[240].recommendation, 'Approve');
  for (const row of rows) {
    if (row.recommendation === 'Hold') assert.ok(row.reason && !row.links.length);
    else assert.ok(row.links.length && row.links.every(link => new URL(link).protocol === 'https:'));
  }
});

test('Fourth Human Body review separates approvals from repeated and inaccurate clues', () => {
  assert.equal(bodyName(4), 'body-4');
  const humanBody = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Another question' }));
  assert.throws(() => reviewedBody(JSON.stringify({ humanBody, elements: [] }), 4), /science-body-4/);
  const rows = bodyDecisions(4);
  assert.equal(rows.filter(r => r.recommendation === 'Approve').length, 133);
  assert.equal(rows.filter(r => r.recommendation === 'Hold').length, 117);
  assert.match(rows[0].reason!, /pancreas/);
  assert.match(rows[165].reason!, /external/);
  assert.equal(rows[55].recommendation, 'Approve');
  for (const row of rows) {
    if (row.recommendation === 'Hold') assert.ok(row.reason && !row.links.length);
    else assert.ok(row.links.length && row.links.every(link => new URL(link).protocol === 'https:'));
  }
});

test('Fifth Human Body review checks the batch and preserves evidence and exclusions', () => {
  assert.equal(bodyName(5), 'body-5');
  const humanBody = Array.from({ length: 250 }, (_, id) => ({ id, question: 'A substitute question' }));
  assert.throws(() => reviewedBody(JSON.stringify({ humanBody, elements: [] }), 5), /science-body-5/);
  const rows = bodyDecisions(5);
  assert.equal(rows.filter(r => r.recommendation === 'Approve').length, 136);
  assert.equal(rows.filter(r => r.recommendation === 'Hold').length, 114);
  assert.match(rows[1].reason!, /vibrations/);
  assert.match(rows[3].reason!, /Human Body 4/);
  assert.ok(rows[136].links.some(link => link.includes('nobelprize.org')));
  for (const row of rows) {
    if (row.recommendation === 'Hold') assert.ok(row.reason && !row.links.length);
    else assert.ok(row.links.length && row.links.every(link => new URL(link).protocol === 'https:'));
  }
});

test('Mythology ties decisions to one ordered export and records evidence or a reason for every row', () => {
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Substitute' }));
  for (const input of [{}, { category: 'SCIENCE', rows }, { category: 'MYTHOLOGY', rows },
    { category: 'MYTHOLOGY', rows: rows.slice(1) }])
    assert.throws(() => reviewedMythology(JSON.stringify(input)), /original 250/);
  const reviewed = mythologyDecisions();
  assert.equal(reviewed.filter(r => r.recommendation === 'Approve').length, 200);
  assert.equal(reviewed.filter(r => r.recommendation === 'Hold').length, 50);
  assert.equal(reviewed.filter(r => r.reason?.startsWith('Repeats')).length, 14);
  assert.match(reviewed[26].reason!, /Hephaestus/);
  assert.ok(reviewed[204].links.some(url => url.includes('critias.html')));
  for (const r of reviewed) {
    if (r.recommendation === 'Hold') assert.ok(r.reason && !r.links.length);
    else assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
  }
});

test('Second Mythology review separates its sources and holds and refuses substitute exports', () => {
  assert.equal(mythologyName(1), 'category-mythology');
  assert.equal(mythologyName(2), 'category-mythology-2');
  assert.throws(() => mythologyDecisions(reviewedMythologyCount + 1), /No decisions/);
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Substitute' }));
  const fake = JSON.stringify({ category: 'MYTHOLOGY', rows });
  assert.throws(() => reviewedMythology(fake, 2), /category-mythology-2.json/);
  assert.throws(() => reviewedMythologyIds(() => fake), /category-mythology.json/);
  const checked = mythologyDecisions(2);
  assert.equal(checked.filter(r => r.recommendation === 'Approve').length, 144);
  assert.equal(checked.filter(r => r.recommendation === 'Hold').length, 106);
  assert.equal(checked.filter(r => r.reason?.startsWith('Repeats')).length, 56);
  assert.match(checked[0].reason!, /batch 1 row 1/);
  assert.match(checked[134].reason!, /tooth/);
  assert.ok(checked[237].links.some(link => link.includes('unesco.org')));
  for (const r of checked) {
    if (r.recommendation === 'Hold') assert.ok(r.reason && !r.links.length);
    else assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
  }
});

test('Third Mythology review preserves sources, prior repeats and within-batch repeats', () => {
  assert.equal(mythologyName(3), 'category-mythology-3');
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Unrelated' }));
  assert.throws(() => reviewedMythology(JSON.stringify({ category: 'MYTHOLOGY', rows }), 3), /category-mythology-3/);
  const checked = mythologyDecisions(3);
  const repeats = checked.filter(r => r.reason?.startsWith('Repeats'));
  assert.equal(checked.filter(r => r.recommendation === 'Approve').length, 133);
  assert.equal(checked.filter(r => r.recommendation === 'Hold').length, 117);
  assert.equal(repeats.length, 85);
  assert.equal(repeats.filter(r => /batch [12]/.test(r.reason!)).length, 72);
  assert.match(checked[38].reason!, /Aeneas and Cupid/);
  assert.match(checked[104].reason!, /row 65/);
  assert.ok(checked[181].links.some(link => link.endsWith('HomerOdyssey19.html')));
  for (const r of checked) {
    if (r.recommendation === 'Hold') assert.ok(r.reason && !r.links.length);
    else assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
  }
});

test('Fourth Mythology review keeps the supported Damon account and holds the reversed claim', () => {
  assert.equal(mythologyName(4), 'category-mythology-4');
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  assert.throws(() => reviewedMythology(JSON.stringify({ category: 'MYTHOLOGY', rows }), 4), /category-mythology-4/);
  const checked = mythologyDecisions(4);
  const repeats = checked.filter(r => r.reason?.startsWith('Repeats'));
  assert.equal(checked.filter(r => r.recommendation === 'Approve').length, 118);
  assert.equal(checked.filter(r => r.recommendation === 'Hold').length, 132);
  assert.equal(repeats.length, 92);
  assert.equal(repeats.filter(r => /batch [123]/.test(r.reason!)).length, 80);
  assert.ok(checked[90].links.some(link => link.includes('Damon_and_Pythias')));
  assert.match(checked[206].reason!, /Damon offered himself/);
  assert.match(checked[142].reason!, /row 92/);
  for (const r of checked) {
    if (r.recommendation === 'Hold') assert.ok(r.reason && !r.links.length);
    else assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
  }
});

test('Hobbies and Pastimes uses its own export and rejects substitute questions or batches', () => {
  const review = reviewFor('HOBBIES_PASTIMES')!;
  assert.equal(review.name(1), 'category-hobbies_pastimes');
  assert.equal(review.name(2), 'category-hobbies_pastimes-2');
  assert.equal(reviewFor('MYTHOLOGY')?.name(1), 'category-mythology');
  assert.equal(reviewFor('OTHER'), undefined);
  assert.throws(() => review.getDecisions(review.count + 1), /No decisions/);
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  for (const category of ['MYTHOLOGY', 'HOBBIES_PASTIMES']) {
    const fake = JSON.stringify({ category, rows });
    assert.throws(() => review.reviewed(fake), /category-hobbies_pastimes.json/);
    assert.throws(() => review.previousIds(() => fake), /original 250/);
  }
});

test('Hobbies and Pastimes records evidence, holds ambiguous clues and excludes repeated facts', () => {
  const checked = reviewFor('HOBBIES_PASTIMES')!.getDecisions();
  assert.equal(checked.filter(r => r.recommendation === 'Approve').length, 177);
  assert.equal(checked.filter(r => r.recommendation === 'Hold').length, 73);
  assert.equal(checked.filter(r => r.reason?.startsWith('Repeats')).length, 9);
  assert.match(checked[30].reason!, /queen/);
  assert.match(checked[179].reason!, /Omaha/);
  assert.ok(checked[123].links.some(link => link.includes('pagat.com')));
  for (const r of checked) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
      if (r.reason.startsWith('Repeats')) {
        const row = Number(/row (\d+)/.exec(r.reason)?.[1]);
        assert.equal(checked[row - 1]?.recommendation, 'Approve');
      }
    }
  }
});

test('Second Hobbies and Pastimes review rejects substitute samples and links repeats to approved facts', () => {
  const review = reviewFor('HOBBIES_PASTIMES')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id }));
  const fake = JSON.stringify({ category: review.category, rows });
  assert.throws(() => review.reviewed(fake, 2), /category-hobbies_pastimes-2.json/);
  const first = review.getDecisions(1);
  const second = review.getDecisions(2);
  assert.equal(second.filter(r => r.recommendation === 'Approve').length, 175);
  assert.equal(second.filter(r => r.recommendation === 'Hold').length, 75);
  const repeats = second.filter(r => r.reason?.startsWith('Repeats'));
  assert.equal(repeats.length, 21);
  assert.equal(repeats.filter(r => r.reason!.includes('batch 1')).length, 14);
  for (const r of second) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
      if (r.reason.startsWith('Repeats')) {
        const refs = Array.from(r.reason.matchAll(/(batch 1 )?row (\d+)/g));
        assert.ok(refs.length);
        for (const [, prior, row] of refs)
          assert.equal((prior ? first : second)[Number(row) - 1]?.recommendation, 'Approve');
      }
    }
  }
  assert.match(second[52].reason!, /compression/);
  assert.match(second[171].reason!, /Castling/);
  assert.ok(second[65].links.some(link => new URL(link).hostname === 'media.wizards.com'));
});

test('Third Hobbies and Pastimes review separates new facts, repeats and ambiguous game rules', () => {
  const review = reviewFor('HOBBIES_PASTIMES')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: review.category, rows }), 3),
    /category-hobbies_pastimes-3.json/);
  const batches = [1, 2, 3].map(batch => review.getDecisions(batch));
  const third = batches[2];
  assert.equal(third.filter(r => r.recommendation === 'Approve').length, 151);
  assert.equal(third.filter(r => r.recommendation === 'Hold').length, 99);
  const repeats = third.filter(r => r.reason?.startsWith('Repeats'));
  assert.equal(repeats.length, 38);
  assert.equal(repeats.filter(r => r.reason!.includes('batch 1')).length, 13);
  assert.equal(repeats.filter(r => r.reason!.includes('batch 2')).length, 15);
  for (const [i, r] of third.entries()) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
      if (!r.reason.startsWith('Repeats')) continue;
      const refs = Array.from(r.reason.matchAll(/(?:batch (\d+) )?row (\d+)/g));
      assert.ok(refs.length);
      for (const [, batch, row] of refs) {
        const original = batches[Number(batch ?? 3) - 1][Number(row) - 1];
        assert.ok(original && original !== r);
        // Both sticker counts and both dice-bubble clues need clarification.
        const sharedAmbiguity = (i === 59 && row === '37') || (i === 178 && row === '236');
        assert.equal(original.recommendation, sharedAmbiguity ? 'Hold' : 'Approve');
      }
    }
  }
  assert.match(third[75].reason!, /euchre/);
  assert.match(third[235].reason!, /Headache/);
  assert.ok(third[166].links.some(link => link.endsWith('/life.pdf')));
});

test('Fourth Hobbies and Pastimes review checks references across all four samples', () => {
  const review = reviewFor('HOBBIES_PASTIMES')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: review.category, rows }), 4),
    /category-hobbies_pastimes-4.json/);
  const batches = [1, 2, 3, 4].map(batch => review.getDecisions(batch));
  const fourth = batches[3];
  assert.equal(fourth.filter(r => r.recommendation === 'Approve').length, 140);
  assert.equal(fourth.filter(r => r.recommendation === 'Hold').length, 110);
  const repeats = fourth.filter(r => r.reason?.startsWith('Repeats'));
  assert.equal(repeats.length, 53);
  assert.deepEqual([1, 2, 3].map(n => repeats.filter(r => r.reason!.includes('batch ' + n)).length), [16, 16, 13]);
  for (const [i, r] of fourth.entries()) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
      if (!r.reason.startsWith('Repeats')) continue;
      const refs = Array.from(r.reason.matchAll(/(?:batch (\d+) )?row (\d+)/g));
      assert.ok(refs.length);
      for (const [, batch, row] of refs) {
        const original = batches[Number(batch ?? 4) - 1][Number(row) - 1];
        assert.ok(original && original !== r);
        // Both questions about the board illustration need a specific edition.
        const sameIllustration = i === 101 && !batch && row === '101';
        assert.equal(original.recommendation, sameIllustration ? 'Hold' : 'Approve');
      }
    }
  }
  assert.match(fourth[39].reason!, /extra occurrence/);
  assert.match(fourth[65].reason!, /2014/);
  assert.ok(fourth[190].links.some(link => link.endsWith('/monins.pdf')));
});

test('Technology review requires the original export and rejects other categories and batches', () => {
  const review = reviewFor('TECHNOLOGY')!;
  assert.equal(review.name(1), 'category-technology');
  assert.equal(review.name(2), 'category-technology-2');
  assert.throws(() => review.getDecisions(review.count + 1), /No decisions/);
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  for (const category of ['TECHNOLOGY', 'HOBBIES_PASTIMES', 'MYTHOLOGY']) {
    const fake = JSON.stringify({ category, rows });
    assert.throws(() => review.reviewed(fake), /category-technology\.json/);
    assert.throws(() => review.previousIds(() => fake), /original 250/);
  }
});

test('Technology records sources, distinguishes patent dates and holds reversed facts', () => {
  const rows = reviewFor('TECHNOLOGY')!.getDecisions();
  assert.equal(rows.filter(r => r.recommendation === 'Approve').length, 199);
  assert.equal(rows.filter(r => r.recommendation === 'Hold').length, 51);
  assert.equal(rows.filter(r => r.reason?.startsWith('Repeats')).length, 7);
  assert.match(rows[47].reason!, /10\.5 and 15/);
  assert.match(rows[135].reason!, /1878/);
  assert.match(rows[196].reason!, /original post or original poster/);
  assert.ok(rows[113].links.some(link => link.endsWith('rfc9110.html#section-15.5.5')));
  for (const r of rows) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
      if (r.reason.startsWith('Repeats')) {
        const row = Number(/row (\d+)/.exec(r.reason)?.[1]);
        assert.equal(rows[row - 1]?.recommendation, 'Approve');
      }
    }
  }
});

test('Second Technology review checks repeat references and separates invention from patent dates', () => {
  const review = reviewFor('TECHNOLOGY')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: review.category, rows }), 2),
    /category-technology-2\.json/);
  const first = review.getDecisions();
  const second = review.getDecisions(2);
  assert.equal(second.filter(r => r.recommendation === 'Approve').length, 186);
  assert.equal(second.filter(r => r.recommendation === 'Hold').length, 64);
  const repeats = second.filter(r => r.reason?.startsWith('Repeats'));
  assert.equal(repeats.length, 17);
  assert.equal(repeats.filter(r => r.reason!.includes('batch 1')).length, 13);
  for (const r of second) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
      if (!r.reason.startsWith('Repeats')) continue;
      const ref = /(batch 1 )?row (\d+)/.exec(r.reason);
      assert.ok(ref);
      const original = (ref[1] ? first : second)[Number(ref[2]) - 1];
      assert.equal(original?.recommendation, 'Approve');
    }
  }
  assert.match(second[62].reason!, /1947/);
  assert.ok(second[119].links.some(link => link.includes('US223898A')));
  assert.match(first[135].reason!, /1878/);
  assert.equal(second[190].recommendation, 'Approve');
});

test('Third Technology review checks references across all three samples and holds ambiguous units', () => {
  const review = reviewFor('TECHNOLOGY')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: review.category, rows }), 3),
    /category-technology-3\.json/);
  const batches = [1, 2, 3].map(batch => review.getDecisions(batch));
  const third = batches[2];
  assert.equal(third.filter(r => r.recommendation === 'Approve').length, 185);
  assert.equal(third.filter(r => r.recommendation === 'Hold').length, 65);
  const repeats = third.filter(r => r.reason?.startsWith('Repeats'));
  assert.equal(repeats.length, 23);
  assert.equal(repeats.filter(r => r.reason!.includes('batch 1')).length, 9);
  assert.equal(repeats.filter(r => r.reason!.includes('batch 2')).length, 11);
  for (const r of third) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
      if (!r.reason.startsWith('Repeats')) continue;
      const ref = /(?:batch (\d+) )?row (\d+)/.exec(r.reason);
      assert.ok(ref);
      const original = batches[Number(ref[1] ?? 3) - 1][Number(ref[2]) - 1];
      assert.equal(original?.recommendation, 'Approve');
    }
  }
  assert.ok(third[11].links.some(link => link.includes('ibm.com/history/watson-jeopardy')));
  assert.match(third[113].reason!, /kibibyte/);
  assert.match(third[243].reason!, /aileron roll/);
  assert.equal(third[244].recommendation, 'Approve');
});

test('Fourth Technology review traces repeats to approved questions and holds disputed dates', () => {
  const review = reviewFor('TECHNOLOGY')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: review.category, rows }), 4),
    /category-technology-4\.json/);
  const batches = [1, 2, 3, 4].map(batch => review.getDecisions(batch));
  const fourth = batches[3];
  assert.equal(fourth.filter(r => r.recommendation === 'Approve').length, 174);
  assert.equal(fourth.filter(r => r.recommendation === 'Hold').length, 76);
  const repeats = fourth.filter(r => r.reason?.startsWith('Repeats'));
  assert.equal(repeats.length, 24);
  assert.equal(repeats.filter(r => r.reason!.includes('batch 1')).length, 7);
  assert.equal(repeats.filter(r => r.reason!.includes('batch 2')).length, 3);
  assert.equal(repeats.filter(r => r.reason!.includes('batch 3')).length, 8);
  for (const [index, r] of fourth.entries()) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
      if (!r.reason.startsWith('Repeats')) continue;
      const ref = /(?:batch (\d+) )?row (\d+)/.exec(r.reason);
      assert.ok(ref);
      if (!ref[1]) assert.ok(Number(ref[2]) <= index);
      const original = batches[Number(ref[1] ?? 4) - 1][Number(ref[2]) - 1];
      assert.equal(original?.recommendation, 'Approve');
    }
  }
  assert.ok(fourth[2].links.some(link => link.includes('www.w3.org/People/Berners-Lee/')));
  assert.match(fourth[108].reason!, /1917/);
  assert.match(fourth[205].reason!, /1997/);
  assert.match(fourth[208].reason!, /pre-ignition/);
});

test('Fifth Technology review checks original rows, earlier approvals and patent dates', () => {
  const review = reviewFor('TECHNOLOGY')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: review.category, rows }), 5),
    /category-technology-5\.json/);
  const batches = [1, 2, 3, 4, 5].map(batch => review.getDecisions(batch));
  const fifth = batches[4];
  assert.equal(fifth.filter(r => r.recommendation === 'Approve').length, 165);
  assert.equal(fifth.filter(r => r.recommendation === 'Hold').length, 85);
  const repeats = fifth.filter(r => r.reason?.startsWith('Repeats'));
  assert.equal(repeats.length, 36);
  const counts = [0, 0, 0, 0, 0];
  for (const [index, r] of fifth.entries()) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
      if (!r.reason.startsWith('Repeats')) continue;
      const ref = /(?:batch (\d+) )?row (\d+)/.exec(r.reason);
      assert.ok(ref);
      const batch = Number(ref[1] ?? 5);
      const row = Number(ref[2]);
      assert.ok(batch >= 1 && batch <= 5 && (batch < 5 || row <= index));
      counts[batch - 1]++;
      const original = batches[batch - 1][row - 1];
      assert.equal(original?.recommendation, 'Approve');
    }
  }
  assert.deepEqual(counts, [8, 6, 9, 9, 4]);
  assert.ok(fifth[11].links.some(link => link === 'https://www.ibm.com/history/deep-blue'));
  assert.match(fifth[35].reason!, /1929/);
  assert.match(fifth[140].reason!, /Weed Eater/);
  assert.match(fifth[205].reason!, /Newtoy/);
});

test('Sixth Technology review checks sources, repeat references and ambiguous clues', () => {
  const review = reviewFor('TECHNOLOGY')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: review.category, rows }), 6),
    /category-technology-6\.json/);
  const batches = [1, 2, 3, 4, 5, 6].map(batch => review.getDecisions(batch));
  const sixth = batches[5];
  assert.equal(sixth.filter(r => r.recommendation === 'Approve').length, 164);
  assert.equal(sixth.filter(r => r.recommendation === 'Hold').length, 86);
  const repeats = sixth.filter(r => r.reason?.startsWith('Repeats'));
  assert.equal(repeats.length, 44);
  const counts = batches.map(() => 0);
  for (const [index, r] of sixth.entries()) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
      if (!r.reason.startsWith('Repeats')) continue;
      const ref = /(?:batch (\d+) )?row (\d+)/.exec(r.reason);
      assert.ok(ref);
      const batch = Number(ref[1] ?? 6);
      const row = Number(ref[2]);
      assert.ok(batch >= 1 && batch <= 6 && (batch < 6 || row <= index));
      counts[batch - 1]++;
      const original = batches[batch - 1][row - 1];
      assert.equal(original?.recommendation, 'Approve');
    }
  }
  assert.deepEqual(counts, [8, 8, 7, 6, 10, 5]);
  assert.match(sixth[6].reason!, /Cloud storage/);
  assert.match(sixth[42].reason!, /Blue and Green/);
  assert.match(sixth[213].reason!, /Bill Lear/);
  assert.ok(sixth[238].links.some(link => link.includes('projectceti.org')));
});

test('General Knowledge review binds the original sample and checks references and holds', () => {
  const review = reviewFor('GENERAL_KNOWLEDGE')!;
  assert.equal(review.name(1), 'category-general_knowledge');
  assert.equal(review.name(2), 'category-general_knowledge-2');
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  const fake = JSON.stringify({ category: review.category, rows });
  assert.throws(() => review.reviewed(fake), /category-general_knowledge\.json/);
  assert.throws(() => review.previousIds(() => fake), /original 250/);
  const first = review.getDecisions(1);
  assert.equal(first.filter(r => r.recommendation === 'Approve').length, 203);
  assert.equal(first.filter(r => r.recommendation === 'Hold').length, 47);
  for (const r of first) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
    }
  }
  assert.match(first[126].reason!, /Barbara Bush/);
  assert.match(first[149].reason!, /defense readiness condition/i);
  assert.ok(first[243].links.some(link => new URL(link).hostname === 'www.scientificamerican.com'));
  assert.equal(first.filter(r => r.reason?.startsWith('Repeats')).length, 5);
  for (const [position, category, batch, original] of [
    [56, 'HOBBIES_PASTIMES', 2, 155], [95, 'TECHNOLOGY', 1, 168],
    [179, 'TECHNOLOGY', 6, 28], [196, 'HOBBIES_PASTIMES', 1, 157],
    [231, 'GENERAL_KNOWLEDGE', 1, 135],
  ] as const) {
    const earlier = reviewFor(category)!;
    assert.ok(first[position - 1].reason?.includes('row ' + original));
    assert.equal(earlier.getDecisions(batch)[original - 1].recommendation, 'Approve');
  }
});

test('Second General Knowledge review checks the export, repeat facts and dated claims', () => {
  const review = reviewFor('GENERAL_KNOWLEDGE')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: review.category, rows }), 2),
    /category-general_knowledge-2\.json/);
  const second = review.getDecisions(2);
  assert.equal(second.filter(r => r.recommendation === 'Approve').length, 196);
  assert.equal(second.filter(r => r.recommendation === 'Hold').length, 54);
  for (const r of second) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
    }
  }
  assert.match(second[53].reason!, /cold cream/);
  assert.match(second[188].reason!, /1996/);
  assert.ok(second[168].links.some(link => new URL(link).hostname === 'www.nobelprize.org'));
  assert.equal(second.filter(r => r.reason?.startsWith('Repeats')).length, 8);
  for (const [position, category, batch, original] of [
    [4, 'GENERAL_KNOWLEDGE', 1, 4], [69, 'GENERAL_KNOWLEDGE', 2, 63],
    [84, 'GENERAL_KNOWLEDGE', 1, 250], [98, 'TECHNOLOGY', 6, 101],
    [176, 'GENERAL_KNOWLEDGE', 1, 26], [201, 'HOBBIES_PASTIMES', 2, 155],
    [204, 'GENERAL_KNOWLEDGE', 1, 66], [219, 'HOBBIES_PASTIMES', 4, 248],
  ] as const) {
    const earlier = reviewFor(category)!;
    const prefix = earlier === review && batch === 2 ? '' : earlier.label + ' batch ' + batch + ' ';
    assert.ok(second[position - 1].reason?.includes(prefix + 'row ' + original));
    assert.equal(earlier.getDecisions(batch)[original - 1].recommendation, 'Approve');
  }
});

test('Third General Knowledge review checks evidence, dated claims and earlier approvals', () => {
  const review = reviewFor('GENERAL_KNOWLEDGE')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: review.category, rows }), 3),
    /category-general_knowledge-3\.json/);
  const third = review.getDecisions(3);
  assert.equal(third.filter(r => r.recommendation === 'Approve').length, 189);
  assert.equal(third.filter(r => r.recommendation === 'Hold').length, 61);
  for (const r of third) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
    }
  }
  assert.match(third[121].reason!, /1971.*1973/);
  assert.match(third[208].reason!, /seal oil and whale blubber/);
  assert.ok(third[0].links.some(link => new URL(link).hostname === 'science.nasa.gov'));
  assert.equal(third.filter(r => r.reason?.startsWith('Repeats')).length, 13);
  for (const [position, category, batch, original] of [
    [3, 'GENERAL_KNOWLEDGE', 1, 3], [5, 'GENERAL_KNOWLEDGE', 1, 5],
    [6, 'MYTHOLOGY', 1, 155], [16, 'GENERAL_KNOWLEDGE', 3, 10],
    [38, 'GENERAL_KNOWLEDGE', 2, 133], [89, 'GENERAL_KNOWLEDGE', 2, 184],
    [92, 'GENERAL_KNOWLEDGE', 1, 91], [110, 'GENERAL_KNOWLEDGE', 1, 142],
    [122, 'GENERAL_KNOWLEDGE', 1, 167], [160, 'GENERAL_KNOWLEDGE', 1, 165],
    [186, 'GENERAL_KNOWLEDGE', 3, 10], [241, 'GENERAL_KNOWLEDGE', 2, 65],
    [246, 'HOBBIES_PASTIMES', 1, 245],
  ] as const) {
    const earlier = reviewFor(category)!;
    const prefix = earlier === review && batch === 3 ? '' : earlier.label + ' batch ' + batch + ' ';
    assert.ok(third[position - 1].reason?.includes(prefix + 'row ' + original));
    assert.equal(earlier.getDecisions(batch)[original - 1].recommendation, 'Approve');
  }
});

function checkGeneralKnowledgeReview(batch: number, approvals: number, repeats: number) {
  const review = reviewFor('GENERAL_KNOWLEDGE')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: review.category, rows }), batch),
    (error: Error) => error.message.includes(review.name(batch) + '.json'));
  const decisions = review.getDecisions(batch);
  assert.equal(decisions.filter(r => r.recommendation === 'Approve').length, approvals);
  assert.equal(decisions.filter(r => r.recommendation === 'Hold').length, 250 - approvals);
  assert.equal(decisions.filter(r => r.reason?.startsWith('Repeats')).length, repeats);
  for (const [index, r] of decisions.entries()) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
      continue;
    }
    assert.ok(r.reason && !r.links.length);
    if (!r.reason.startsWith('Repeats')) continue;
    const ref = /(?:(General Knowledge|Technology|Hobbies & Pastimes) batch (\d+) )?row (\d+)\b/.exec(r.reason);
    assert.ok(ref);
    const earlier = ref[1] === 'Technology' ? reviewFor('TECHNOLOGY')! :
      ref[1] === 'Hobbies & Pastimes' ? reviewFor('HOBBIES_PASTIMES')! : review;
    const originalBatch = Number(ref[2] ?? batch), position = Number(ref[3]);
    if (earlier === review) assert.ok(originalBatch < batch || (originalBatch === batch && position <= index));
    assert.equal(earlier.getDecisions(originalBatch)[position - 1]?.recommendation, 'Approve');
  }
  return decisions;
}

test('Fourth General Knowledge review checks evidence, dates and repeat references', () => {
  const fourth = checkGeneralKnowledgeReview(4, 189, 20);
  assert.match(fourth[184].reason!, /1856/);
  assert.match(fourth[207].reason!, /2020/);
});

test('Fifth General Knowledge review checks repeats, model years and founder names', () => {
  const fifth = checkGeneralKnowledgeReview(5, 180, 21);
  assert.match(fifth[70].reason!, /1967 model year.*1966/);
  assert.match(fifth[168].reason!, /Anna Mary Carty Shoen/);
  assert.ok(fifth[128].links.some(link => new URL(link).hostname === 'www.nps.gov'));
});

test('Sixth General Knowledge review checks repeat facts, names and product dates', () => {
  const sixth = checkGeneralKnowledgeReview(6, 178, 27);
  assert.match(sixth[125].reason!, /Charles Browne Fleet/);
  assert.match(sixth[134].reason!, /1933/);
  assert.ok(sixth[184].links.some(link => new URL(link).hostname === 'www.zippo.com'));
  assert.ok(sixth[21].links.some(link => new URL(link).hostname === 'www.nobelprize.org'));
});

function checkHistoryReview(batch: number, approvals: number, repeats: [number, string, number, number][]) {
  const review = reviewFor('HISTORY')!;
  const rows = Array.from({ length: 250 }, (_, id) => ({ id, question: 'Replacement' }));
  assert.throws(() => review.reviewed(JSON.stringify({ category: 'HISTORY', rows }), batch),
    (error: Error) => error.message.includes(review.name(batch) + '.json'));
  const decisions = review.getDecisions(batch);
  assert.equal(decisions.filter(r => r.recommendation === 'Approve').length, approvals);
  assert.equal(decisions.filter(r => r.recommendation === 'Hold').length, 250 - approvals);
  for (const r of decisions) {
    if (r.recommendation === 'Approve') {
      assert.ok(r.links.length && r.links.every(link => new URL(link).protocol === 'https:'));
    } else {
      assert.ok(r.reason && !r.links.length);
    }
  }
  assert.equal(decisions.filter(r => r.reason?.startsWith('Repeats')).length, repeats.length);
  for (const [position, category, earlierBatch, original] of repeats) {
    const match = decisions[position - 1];
    assert.equal(match.recommendation, 'Hold');
    assert.ok(match.reason!.startsWith('Repeats') && match.reason!.includes('row ' + original));
    if (category === 'HISTORY') assert.ok(earlierBatch < batch || (earlierBatch === batch && original < position));
    assert.equal(reviewFor(category)!.getDecisions(earlierBatch)[original - 1].recommendation, 'Approve');
  }
  return decisions;
}

test('First History review protects the export and records evidence, exclusions and earlier matches', () => {
  const first = checkHistoryReview(1, 203, [
    [33, 'MYTHOLOGY', 2, 56], [105, 'GENERAL_KNOWLEDGE', 1, 74], [157, 'HISTORY', 1, 127],
    [177, 'TECHNOLOGY', 1, 168], [244, 'HISTORY', 1, 6],
  ]);
  assert.match(first[1].reason!, /Farnsworth/);
  assert.match(first[166].reason!, /birthplace/);
  assert.ok(first[196].links.some(link => new URL(link).hostname === 'www.law.cornell.edu'));
});

test('Second History review checks references, repeat facts and the original batch', () => {
  const second = checkHistoryReview(2, 195, [
    [39, 'HISTORY', 1, 108], [69, 'HISTORY', 1, 186], [152, 'HISTORY', 2, 88],
    [154, 'HISTORY', 2, 93], [201, 'HISTORY', 1, 98], [225, 'GENERAL_KNOWLEDGE', 4, 95],
  ]);
  assert.match(second[24].reason!, /sealed/);
  assert.match(second[72].reason!, /William Safire/);
  assert.ok(second[73].links.some(link => new URL(link).hostname === 'www.archives.gov'));
});

test('Third History review checks sources, chronology and previous approvals across categories', () => {
  const third = checkHistoryReview(3, 205, [
    [6, 'HISTORY', 2, 244], [30, 'TECHNOLOGY', 1, 5], [45, 'GENERAL_KNOWLEDGE', 2, 169],
    [60, 'HISTORY', 1, 61], [65, 'HISTORY', 2, 26], [70, 'HISTORY', 3, 39],
    [132, 'HISTORY', 3, 14], [156, 'HISTORY', 1, 96], [161, 'HISTORY', 1, 209],
    [171, 'HISTORY', 2, 123], [183, 'HISTORY', 1, 25], [186, 'HISTORY', 1, 178],
    [201, 'HISTORY', 3, 52], [220, 'HISTORY', 2, 18], [226, 'GENERAL_KNOWLEDGE', 2, 106],
  ]);
  assert.match(third[112].reason!, /1493/);
  assert.match(third[228].reason!, /1908/);
  assert.ok(third[224].links.some(link => new URL(link).hostname === 'www.archives.gov'));
});

test('Fourth History review checks sources, earlier matches and misleading dates', () => {
  const fourth = checkHistoryReview(4, 191, [
    [15, 'HISTORY', 3, 52], [17, 'HISTORY', 3, 155], [27, 'GENERAL_KNOWLEDGE', 2, 11],
    [33, 'HISTORY', 3, 33], [63, 'HISTORY', 3, 58], [75, 'HISTORY', 1, 76],
    [79, 'HISTORY', 3, 80], [93, 'HISTORY', 3, 52], [94, 'HISTORY', 1, 204],
    [97, 'HISTORY', 2, 93], [98, 'HISTORY', 1, 31], [99, 'HISTORY', 3, 109],
    [113, 'HISTORY', 1, 41], [121, 'HISTORY', 3, 52], [133, 'HISTORY', 2, 182],
    [141, 'HISTORY', 3, 192], [222, 'HISTORY', 2, 18], [246, 'HISTORY', 3, 52],
  ]);
  assert.match(fourth[123].reason!, /1948/);
  assert.match(fourth[134].reason!, /1950/);
  assert.ok(fourth[86].links.some(link => new URL(link).hostname === 'www.archives.gov'));
});

test('Fifth History review separates earlier matches, answer mismatches and sourced recommendations', () => {
  const fifth = checkHistoryReview(5, 191, [
    [3, 'HISTORY', 1, 166], [27, 'HISTORY', 1, 163], [32, 'HISTORY', 2, 234],
    [56, 'HISTORY', 2, 221], [68, 'HISTORY', 4, 29], [95, 'HISTORY', 4, 122],
    [108, 'HISTORY', 4, 153], [112, 'HISTORY', 1, 41], [126, 'GENERAL_KNOWLEDGE', 6, 234],
    [135, 'HISTORY', 4, 31], [148, 'HISTORY', 1, 237], [161, 'HISTORY', 5, 159],
    [177, 'HISTORY', 1, 181], [182, 'HISTORY', 2, 67], [190, 'HISTORY', 1, 236],
    [212, 'HISTORY', 3, 27], [239, 'HISTORY', 1, 142], [248, 'HISTORY', 4, 155],
  ]);
  assert.match(fifth[114].reason!, /Missouri/);
  assert.match(fifth[132].reason!, /CKRQh9i1cn0/);
  assert.match(fifth[151].reason!, /Harry S. Truman/);
  assert.ok(fifth[196].links.some(link => new URL(link).hostname === 'www.archives.gov'));
});

test('Sixth History review checks prior matches, dates, ambiguous clues and source links', () => {
  const sixth = checkHistoryReview(6, 190, [
    [16, 'HISTORY', 5, 26], [21, 'TECHNOLOGY', 4, 13], [33, 'HISTORY', 2, 112],
    [41, 'HISTORY', 3, 41], [76, 'HISTORY', 2, 76], [77, 'MYTHOLOGY', 4, 74],
    [95, 'HISTORY', 6, 25], [110, 'HISTORY', 3, 208], [114, 'HISTORY', 3, 248],
    [119, 'GENERAL_KNOWLEDGE', 4, 79], [123, 'HISTORY', 1, 134], [154, 'HISTORY', 6, 96],
    [163, 'HISTORY', 2, 163], [169, 'HISTORY', 5, 50], [180, 'HISTORY', 3, 177],
    [220, 'HISTORY', 3, 54], [224, 'HISTORY', 5, 221], [246, 'HISTORY', 5, 99],
  ]);
  assert.match(sixth[0].reason!, /crewed/);
  assert.match(sixth[58].reason!, /1950/);
  assert.match(sixth[163].reason!, /1687/);
  assert.ok(sixth[241].links.some(link => link === 'https://www.archives.gov/founding-docs/constitution-transcript'));
});

test('Seventh History review checks overlaps, inaccurate premises and evidence', () => {
  const seventh = checkHistoryReview(7, 181, [
    [1, 'HISTORY', 5, 1], [16, 'HISTORY', 4, 73], [25, 'HISTORY', 3, 52],
    [54, 'HISTORY', 2, 18], [57, 'HISTORY', 4, 29], [82, 'HISTORY', 6, 240],
    [93, 'HISTORY', 5, 29], [108, 'HISTORY', 6, 153], [125, 'GENERAL_KNOWLEDGE', 4, 7],
    [161, 'HISTORY', 1, 35], [163, 'HISTORY', 4, 28], [192, 'HISTORY', 3, 78],
    [195, 'HISTORY', 5, 80], [244, 'HISTORY', 7, 92],
  ]);
  assert.match(seventh[146].reason!, /no formal vow/);
  assert.match(seventh[165].reason!, /EG8cBrtKwaw/);
  assert.match(seventh[235].reason!, /CvrKq4XWBQI/);
  assert.ok(seventh[211].links.some(link => new URL(link).hostname === 'www.nasa.gov'));
});

test('Science pilot rejects substitute reports and records evidence or a reason for all 150 decisions', () => {
  const humanBody = Array.from({ length: 150 }, (_, id) => ({ id }));
  const elements = Array.from({ length: 37 }, (_, id) => ({ id: 200 + id }));
  for (const report of [{}, { humanBody }, { humanBody, elements }, { humanBody, elements: [] }])
    assert.throws(() => reviewedPilot(JSON.stringify(report)), /original 150/);
  const decisions = pilotDecisions();
  assert.equal(decisions.filter(d => d.recommendation === 'Approve').length, 108);
  assert.equal(decisions.filter(d => d.recommendation === 'Hold').length, 42);
  assert.match(decisions[89].reason!, /adenoidectomy/);
  for (const row of decisions) {
    if (row.recommendation === 'Hold') assert.ok(row.reason && !row.links.length);
    else assert.ok(row.links.length && row.links.every(link => new URL(link).protocol === 'https:'));
  }
});

test('Science pilot preserves chemical case and spreads the body sample over the full pool', () => {
  const search = sciencePilotSymbols();
  const check = (question: string, answer: string, wrongOptions: string[] = []) =>
    scienceCandidate({ question, answer, wrongOptions }, search);
  assert.equal(check('The chemical symbol Ni stands for which element?', 'Nickel')?.kind, 'Element');
  assert.equal(check('The chemical symbol NI stands for which element?', 'Nickel'), undefined);
  assert.equal(check('The chemical symbol Ni stands for which element?', 'Nitrogen'), undefined);
  assert.equal(check('The chemical symbol Ni stands for which element?', 'Nickel', ['Nickel']), undefined);
  assert.equal(check('The symbol Ni represents which element in water?', 'Nickel'), undefined);
  assert.equal(check('Identify the element represented by Ni.', 'Nickel'), undefined);
  assert.deepEqual(scienceSample([], 150), []);
  assert.deepEqual(scienceSample([1, 2], 150), [1, 2]);
  const sample = scienceSample(Array.from({ length: 3310 }, (_, i) => i), 150);
  assert.equal(new Set(sample).size, 150);
  assert.ok(sample[0] < 20 && sample[149] > 3290);
});

test('Science follow-up checks additional whole element clues with exact chemical case', () => {
  const search = scienceFollowUp();
  const check = (question: string, answer: string, wrongOptions: string[] = []) =>
    scienceCandidate({ question, answer, wrongOptions }, search);
  assert.equal(check('Identify the element represented by Ar.', 'Argon')?.kind, 'Element');
  assert.equal(check('Name the element with the chemical symbol Co.', 'Cobalt')?.kind, 'Element');
  assert.equal(check('Identify the element represented by CO.', 'Cobalt'), undefined);
  assert.equal(check('Identify the element represented by Ar and used in lamps.', 'Argon'), undefined);
  assert.equal(check('Ar represents which element?', 'Oxygen'), undefined);
  assert.equal(check('Ar represents which element?', 'Argon', ['Argon']), undefined);
  assert.equal(check('State the symbol for cobalt.', 'CO'), undefined);
  assert.equal(check('State the symbol for cobalt.', 'Co')?.kind, 'Symbol');
  assert.equal(check('Identify the element with atomic number 18.', 'Argon')?.kind, 'Element');
  assert.equal(check('Give the atomic number of argon.', '18')?.kind, 'Atomic number');
  assert.equal(check('What is the symbol for argon?', 'Ar'), undefined);
});

test('Science preview preserves chemical case, subscripts and atomic numbers', () => {
  const search = scienceSearch([]);
  const find = (question: string, answer: string, wrongOptions: string[] = []) =>
    scienceCandidate({ question, answer, wrongOptions }, search);
  assert.equal(find('What is the chemical formula for water?', 'H₂O')?.kind, 'Formula');
  assert.equal(find('What is the formula for water?', 'H2O', ['H₂O']), undefined);
  assert.equal(find('What is the chemical formula for carbon monoxide?', 'Co'), undefined);
  assert.equal(find('What is the chemical formula for carbon monoxide?', 'CO')?.kind, 'Formula');
  assert.equal(find('What is the chemical symbol for cobalt?', 'CO'), undefined);
  assert.equal(find('Co is the symbol for which element?', 'Cobalt')?.kind, 'Element');
  assert.equal(find('CO is the symbol for which element?', 'Cobalt'), undefined);
  assert.equal(find('Which element has 13 protons?', 'Aluminium', ['Aluminum']), undefined);
  assert.equal(find('Which element has 13 protons?', 'Aluminium')?.kind, 'Element');
  assert.equal(find('How many protons does gold have?', '79')?.kind, 'Atomic number');
  assert.equal(find('How many protons does gold have?', '-79'), undefined);
  assert.equal(find('What is the formula for carbon?', 'C or CO2'), undefined);
});

test('Science preview flags competing quantities and checks complete medical and space clues', () => {
  const search = scienceSearch([]);
  const find = (question: string, answer: string, wrongOptions: string[] = []) =>
    scienceCandidate({ question, answer, wrongOptions }, search);
  assert.equal(find('The joule is the SI unit of what quantity?', 'Energy', ['Work']), undefined);
  assert.equal(find('What does a newton measure?', 'Force')?.kind, 'Quantity');
  assert.equal(find('What does MRI stand for?', 'Magnetic resonance imaging')?.kind, 'Medical');
  assert.equal(find('What does the medical prefix cardio- mean?', 'Heart')?.kind, 'Root');
  assert.equal(find('What is the brightest star in the constellation Lyra?', 'Vega')?.kind, 'Star');
  assert.equal(find('Which planet is known as the Red Planet?', 'Mars')?.kind, 'Planet');
  assert.equal(find('Who was the first woman in space?', 'Valentina Tereshkova')?.kind, 'First');
  assert.equal(find('Who was the first American woman in space?', 'Valentina Tereshkova'), undefined);
  assert.equal(scienceCandidate({ question: 'What does a newton measure?', answer: 'Force', timeSensitiveOverride: true }, search), undefined);
});

test('Science definition matches are independent of the answer and reject ties and ambiguous synonyms', () => {
  const entries = parseNouns([
    '  License header',
    '00000001 08 n 02 clavicle 0 collarbone 0 000 | bone joining shoulder and breastbone',
    '00000002 06 n 02 barometer 0 pressure_gauge 0 000 | instrument measuring atmospheric pressure; "example"',
    '00000003 06 n 01 ruler 0 000 | instrument measuring length',
  ].join('\n'));
  const search = scienceSearch(entries);
  const question = 'Which instrument measures atmospheric pressure?';
  const hit = scienceCandidate({ question, answer: 'Barometer' }, search);
  assert.equal(hit?.sense, '00000002');
  assert.equal(hit?.evidence, 'instrument measuring atmospheric pressure');
  assert.equal(scienceCandidate({ question, answer: 'Ruler' }, search), undefined);
  assert.equal(scienceCandidate({ question, answer: 'Barometer', wrongOptions: ['Pressure gauge'] }, search), undefined);
  assert.equal(search('Which instrument does not measure atmospheric pressure?'), undefined);
  const synonym = 'What is the anatomical name for the collarbone?';
  assert.equal(scienceCandidate({ question: synonym, answer: 'Clavicle' }, search)?.kind, 'Definition');
  const tie = scienceSearch([...entries, { sense: 'other', labels: ['collarbone'], gloss: entries[1].gloss }]);
  assert.equal(tie(question), undefined);
  assert.equal(tie(synonym), undefined);
});

test('Geography review binds the exact export and keeps ambiguous clues out of approvals', () => {
  for (const size of [0, 226, 227, 228]) {
    const substitute = { rows: Array.from({ length: size }, (_, id) => ({ id })) };
    assert.throws(() => reviewedGeography(JSON.stringify(substitute)), /geography-review/);
  }
  const holds = geographyHolds();
  assert.equal(holds.size, 17);
  assert.ok([...holds].every(([i, reason]) => i >= 1 && i <= 227 && reason.trim()));
  assert.match(holds.get(194)!, /Foss/);
  assert.match(holds.get(56)!, /Dane/);
  holds.clear();
  assert.equal(geographyHolds().size, 17);
});

test('Geography follow-up approval rejects substitutes and separates the two sets of holds', () => {
  for (const size of [0, 206, 207, 208, 227]) {
    const substitute = { rows: Array.from({ length: size }, (_, id) => ({ id })) };
    assert.throws(() => reviewedGeography(JSON.stringify(substitute), true), /geography-follow-up/);
  }
  const held = geographyHolds(true);
  assert.deepEqual([...held.keys()], [11, 13, 27, 52, 99, 183]);
  assert.match(held.get(13)!, /federal city/);
  assert.equal(geographyHolds().has(13), false);
  held.clear();
  assert.equal(geographyHolds(true).size, 6);
  assert.equal(geographyHolds().size, 17);
});

test('Geography follow-up covers new prompts and skips ambiguous regions and conflicting options', () => {
  const search = geographyFollowUp();
  const find = (question: string, answer: string, wrongOptions: string[] = []) =>
    geographyCandidate({ question, answer, wrongOptions }, search);
  assert.equal(find('On which continent is the Gambia?', 'Africa')?.kind, 'Continent');
  assert.equal(find('On which continent is Myanmar?', 'Asia')?.subject, 'Myanmar');
  assert.equal(find('On which continent is Sweden?', 'Europe')?.evidence, 'Sweden in Europe');
  assert.equal(find('On which continent is Sweden?', 'Asia'), undefined);
  assert.equal(find('On which continent is Sweden?', 'Europe', ['Europe']), undefined);
  assert.equal(find('On which continent is Russia?', 'Europe'), undefined);
  assert.equal(find('On which continent is Australia?', 'Oceania'), undefined);
  assert.equal(find('On which continent is Sweden not located?', 'Europe'), undefined);
  assert.equal(find('State the capital city of Vietnam.', 'Hanoi')?.kind, 'Capital');
  assert.equal(find('State the capital city of Vietnam.', 'Hanoi', ['Ha Noi']), undefined);
  assert.equal(find('State the capital of South Africa.', 'Pretoria'), undefined);
  assert.equal(find('What is the state capital of Florida?', 'Tallahassee'), undefined);
});

test('geography preview resolves locations before comparing answers and excludes ambiguous places', () => {
  const search = geographySearch([
    ['London', 'United Kingdom', 'England', '1'], ['London', 'Canada', 'Ontario', '2'],
    ['Oak Park', 'United States', 'Illinois', '3'], ['Oak Park', 'United States', 'Michigan', '4'],
    ['Bristol', 'United Kingdom', 'England', '5'],
  ]);
  const find = (question: string, answer: string, wrongOptions: string[] = []) =>
    geographyCandidate({ question, answer, wrongOptions }, search);
  assert.equal(find('In which country is London?', 'Canada'), undefined);
  assert.equal(find('In which country is the city of London?', 'UK'), undefined);
  assert.equal(find('Which US state is Oak Park in?', 'Michigan'), undefined);
  assert.equal(find('Oak Park is in which country?', 'USA')?.kind, 'City to country');
  assert.equal(find('In which country is Bristol?', 'United Kingdom', ['UK']), undefined);
  assert.equal(find('In which country is Bristol?', 'England'), undefined);
  assert.equal(find('What is the state capital of France?', 'Paris'), undefined);
  assert.equal(find('What is the capital of Georgia?', 'Atlanta'), undefined);
  assert.equal(find('What is the capital of the US state of Georgia?', 'Atlanta')?.kind, 'State capital');
  assert.equal(find('Tbilisi is the capital of which country?', 'Georgia')?.kind, 'Country from capital');
  assert.equal(find('What is the capital of South Africa?', 'Pretoria'), undefined);
});

test('geography preview checks full clues, demonyms, state nicknames and all named river cities', () => {
  const search = geographySearch([]);
  const find = (question: string, answer: string, wrongOptions: string[] = []) =>
    geographyCandidate({ question, answer, wrongOptions }, search);
  const denmark = 'What is the name for a person from Denmark?';
  assert.equal(find(denmark, 'Dane (Danish)')?.kind, 'Nationality');
  assert.equal(find(denmark, 'Dane (Swedish)'), undefined);
  assert.equal(find(denmark, 'Dane', ['Danish']), undefined);
  assert.equal(find(denmark, 'Danish'), undefined);
  assert.equal(find("Which US state is nicknamed 'The Last Frontier'?", 'Alaska')?.kind, 'State nickname');
  assert.equal(find('Which US state is not nicknamed the Sunshine State?', 'Florida'), undefined);
  assert.equal(find('Which country was formerly known as Siam?', 'Thailand')?.kind, 'Former name');
  assert.equal(find('Which country is called Suomi by its people?', 'Finland')?.kind, 'Local name');
  assert.equal(find('What is the highest mountain in Japan?', 'Mount Fuji')?.kind, 'Highest point');
  assert.equal(find('Which country uses the internet domain .uk?', 'UK')?.kind, 'Internet code');
  const river = 'Which river flows through Vienna, Budapest and Belgrade?';
  assert.equal(find(river, 'Danube')?.subject, 'Vienna, Budapest, Belgrade');
  assert.equal(find('Rome stands on which river?', 'Tiber')?.kind, 'River');
  assert.equal(find(river, 'Rhine'), undefined);
  assert.equal(find(river, 'Danube', ['River Danube']), undefined);
  assert.equal(find('Which river flows through Paris and London?', 'Seine'), undefined);
  assert.equal(find('Which river flows through Paris and Atlantis?', 'Seine'), undefined);
  assert.equal(geographyCandidate({ question: river, answer: 'Danube', timeSensitiveOverride: true }, search), undefined);
});

test('book preview ranks plot clues before comparing the stored title and respects author and year', () => {
  const book = { page: '12', title: 'Winter Tides', author: 'Alice Jones', date: '1893-05', plot: 'Meredith hunts a stolen ruby in Leeds.' };
  const other = { ...book, page: '13', title: 'City Lights', author: 'Robin Green', plot: 'Meredith hunts a stolen ruby in York.' };
  const filler = Array.from({ length: 100 }, (_, i) => ({ ...other, title: 'Book ' + i, plot: 'Travel.' }));
  const search = bookSearch([book, other, ...filler]);
  const input = { question: 'Which 1893 Alice Jones novel follows Meredith as she hunts a stolen ruby?', answer: book.title };
  const hit = bookCandidate(input, search);
  assert.equal(hit?.kind, 'Title');
  assert.equal(hit?.sources[0].url, 'https://en.wikipedia.org/?curid=12');
  assert.ok(hit?.matched?.includes('ruby'));
  assert.equal(bookCandidate({ ...input, answer: other.title }, search), undefined);
  assert.equal(bookCandidate({ ...input, wrongOptions: ['The Winter Tides'] }, search), undefined);
  assert.equal(search(input.question.replace('1893', '1894')), undefined);
  assert.equal(search(input.question.replace('Alice Jones ', '')), undefined);
  assert.equal(search(input.question.replace('hunts', 'never hunts')), undefined);
  assert.equal(search('Which Alice Jones novel was published first?'), undefined);
});

test('book preview checks named works for a common author and refuses ambiguous or conflicting credits', () => {
  const a = { page: '101', title: 'The Lost Harbour: A Voyage', author: 'Alex Stone', date: '', plot: '' };
  const b = { ...a, page: '102', title: 'New Horizons' };
  const input = { question: 'Which novelist wrote The Lost Harbour and New Horizons?', answer: 'Alex Stone' };
  const search = bookSearch([a, b]);
  assert.equal(bookCandidate(input, search)?.sources.length, 2);
  assert.equal(bookCandidate({ ...input, answer: 'Stone' }, search), undefined);
  assert.equal(bookCandidate({ ...input, wrongOptions: ['Alex Stone'] }, search), undefined);
  assert.equal(search('Who wrote Harbour?'), undefined);
  assert.equal(bookSearch([a, { ...b, author: 'John Smith' }])(input.question), undefined);
  assert.equal(bookSearch([a, { ...b, author: '' }])(input.question), undefined);
  assert.equal(bookSearch([a, b, { ...b, title: 'The Lost Harbour' }])(input.question), undefined);
});

test('film preview finds a title from clues alone and rejects ties, conflicting options and changed answers', () => {
  const film = {
    title: 'Lake Quest', year: 2001, cast: ['Asha Brooks', 'Rob Winter'], genres: ['Mystery'],
    href: 'Lake_Quest', extract: 'A botanist traces a missing kayak near a waterfall.',
  };
  const other = Array.from({ length: 100 }, (_, i) => ({ ...film, title: 'Other ' + i, cast: [], extract: 'Space.' }));
  const search = filmSearch([...other, film]);
  const input = { question: 'Which 2001 film stars Asha Brooks as a botanist searching for a kayak near a waterfall?', answer: film.title };
  assert.equal(search(input.question)?.film.title, film.title);
  const row = filmCandidate(input, search)!;
  assert.deepEqual(row.missing, ['searching']);
  assert.ok(!('status' in row));
  assert.equal(filmCandidate({ ...input, answer: 'Other 1' }, search), undefined);
  assert.equal(filmCandidate({ ...input, wrongOptions: ['The Lake Quest'] }, search), undefined);
  assert.equal(search(input.question.replace('2001', '2002')), undefined);
  assert.equal(search(input.question.replace('stars', 'does not star')), undefined);
  assert.equal(search('Which 2001 film stars Asha Brooks?'), undefined);
  const tied = filmSearch([...other, film, { ...film, title: 'A Different Film' }]);
  assert.equal(tied(input.question), undefined);
});

test('sample approvals reject other film reports, missing rows and unrelated 100-row batches', () => {
  for (const data of [{}, { rows: [] }, { rows: Array.from({ length: 100 }, (_, id) => ({ id })) }])
    assert.throws(() => sampleFilmReview(JSON.stringify(data)), /film-sample/);
});

test('remaining film decisions reject a different export even with the expected number of rows', () => {
  for (const data of [{}, { rows: [] }, { rows: Array.from({ length: 1250 }, (_, id) => ({ id })) }])
    assert.throws(() => remainingFilmReview(JSON.stringify(data)), /film-remaining/);
  const holds = remainingHolds();
  assert.match(holds.get(433)!, /Azteca/);
  assert.match(holds.get(1084)!, /Infinity War/);
  assert.equal(holds.has(1), false);
  assert.equal(supportingLink(1247), 'https://www.oscars.org/oscars/ceremonies/1966');
  assert.equal(supportingLink(1237), 'https://en.wikipedia.org/wiki/Mean_Girls_(musical)');
  assert.equal(supportingLink(1), undefined);
});

test('film follow-up rejects substitute reports and samples the remainder without selecting by rank', () => {
  assert.throws(() => firstFilmReview('{"rows":[]}'), /original/);
  const rows = Array.from({ length: 260 }, (_, id) => ({ id }));
  const excluded = new Set(rows.slice(0, 100).map((r) => r.id));
  const sample = sampleRemaining(rows, excluded);
  assert.equal(new Set(sample.map((r) => r.id)).size, 100);
  assert.ok(sample.every((r) => r.id >= 100));
  assert.ok(sample.some((r) => r.id >= 200));
  assert.deepEqual(sampleRemaining([...rows].reverse(), excluded), sample);
  assert.equal(sampleRemaining(rows.slice(0, 105), excluded).length, 5);
});

test('unsupported preview pages only active Unsupported records even with explicit IDs', async () => {
  const params = new Map<string, unknown>();
  const request = {
    input(name: string, _type: unknown, value: unknown) { params.set(name, value); return this; },
    query(text: string) {
      assert.match(text, /SELECT TOP \(50\) q.QuestionId/);
      assert.match(text, /s.Code = 'Active' AND s.IsSelectable = 1 AND fs.Code = 'Unsupported'/);
      assert.match(text, /q.QuestionId > @afterId/);
      assert.match(text, /OPENJSON\(@ids\)/);
      assert.match(text, /ORDER BY q.QuestionId$/);
      assert.doesNotMatch(text, /\b(UPDATE|MERGE|INSERT|DELETE|EXEC)\b/i);
      return { recordset: [] };
    },
  };
  await loadBankQuestions({ NVarChar: () => null } as never, { request: () => request } as never, {
    selection: 'unsupported', ids: [51, 52], limit: 50, afterId: 50, staleDays: 180, timeSensitiveDays: 30,
  });
  assert.equal(params.get('afterId'), 50);
});

test('fixed reference checks derive exact answers from the question, including on normal rechecks', async () => {
  const log: string[] = [];
  const fc = new FactChecker(baseConfig(), fakeFetch([], log));
  for (const [question, answer] of [
    ['Which US state has the postal abbreviation ME?', 'Maine'],
    ['What word represents the letter J in the NATO phonetic alphabet?', 'Juliett'],
    ['Which letter does “X-ray” represent in the NATO phonetic alphabet?', 'X'],
    ['What is the twenty-first letter of the Greek alphabet?', 'Phi'],
    ['Which planet is third from the Sun?', 'Earth'],
    ['In order from the Sun, what position is Neptune?', 'Eighth'],
    ['Phobos is a moon of which planet?', 'Mars'],
    ['What is the SI unit of electric current?', 'Ampere'],
    ['To which group of the periodic table does sodium belong: noble gases, alkali metals, alkaline earth metals or halogens?', 'Alkali metals'],
    ['What is the product of 25 and 40?', '1000'],
    ['What is 25 per cent of 90?', '22.5'],
  ]) {
    const checked = await fc.check({ question, answer }, true);
    assert.equal(checked.status, 'Verified', question);
    assert.match(checked.checker, /^reference:/);
    assert.deepEqual(await fc.check({ question, answer }), checked);
    assert.equal((await fc.check({ question, answer: 'Wrong' }, true)).status, 'Unconfirmed');
    assert.equal((await fc.check({ question, answer, wrongOptions: [answer] }, true)).status, 'Disputed');
  }
  assert.equal(log.length, 0);
});

test('reference scan leaves ambiguous, live and out-of-scope claims alone without visiting web sources', async () => {
  const log: string[] = [];
  const fc = new FactChecker(baseConfig(), fakeFetch([], log));
  for (const question of [
    'The joule is the SI unit of what quantity?', 'What is the capital of Kuwait?',
    'Which planet is ninth from the Sun?', 'Which planet is third from the Sun in a novel?',
    'What is the difference of 3 and 10?', 'Which US state has the postal abbreviation PR?',
  ]) assert.equal((await fc.check({ question, answer: 'Earth' }, true)).status, 'Unsupported', question);
  const example = { question: 'What is the SI unit of energy?', answer: 'Joule' };
  assert.equal((await fc.check({ ...example, wrongOptions: ['J'] }, true)).status, 'Disputed');
  assert.equal((await fc.check({ ...example, timeSensitiveOverride: true }, true)).status, 'Unsupported');
  assert.equal((await fc.check({ ...example, subCategory: 'Charts' }, true)).status, 'ManualCheck');
  assert.equal((await fc.check({ question: 'What is the sum of 5 and 7?', answer: '12', wrongOptions: ['24/2'] }, true)).status, 'Disputed');
  assert.equal(log.length, 0);
});

test('Wikidata looks up the role without descriptive clues, keeps film years and omits unrelated links', async () => {
  const log: string[] = [];
  const fc = new FactChecker(baseConfig(), fakeFetch([
    wbSearch({ 'This Way Up': [['Q1', 'This Way Up']], 'American Graffiti': [['Q2', 'American Graffiti']],
      Batman: [['Q3', 'Batman Province'], ['Q4', 'Batman']] }),
    sparql({ 'p:P161': [] }),
  ], log));
  for (const [question, role] of [
    ["Who played Shona, the sister of Aisling Bea’s character, in This Way Up?", 'shona'],
    ['Who played drag racer Bob Falfa in American Graffiti?', 'bob falfa'],
    ['Who played Vicki Vale in the 1989 film Batman?', 'vicki vale'],
  ]) {
    const result = await fc.check({ question, answer: 'Example' });
    assert.equal(result.status, 'NotFound', result.detail);
    assert.equal(result.sourceUrl, undefined);
    const query = new URL(log[log.length - 1]).searchParams.get('query')!;
    assert.ok(query.includes('LCASE(STR(?roleName)) = "' + role + '"'), query);
    assert.equal(query.includes('YEAR(?released) = 1989'), role === 'vicki vale');
  }
});

test('A matching role cites the credited work even when it was not the first search result', async () => {
  const fc = new FactChecker(baseConfig(), fakeFetch([
    wbSearch({ Batman: [['Q3', 'Batman Province'], ['Q4', 'Batman']] }),
    sparql({ 'p:P161': [{ item: uri('Q4'), actor: uri('Q5'), actorLabel: literal('Kim Basinger'), roleName: literal('Vicki Vale') }] }),
  ]));
  const result = await fc.check({ question: 'Who played Vicki Vale in the 1989 film Batman?', answer: 'Kim Basinger' });
  assert.equal(result.status, 'Verified', result.detail);
  assert.equal(result.sourceUrl, 'https://www.wikidata.org/wiki/Q4');
});

test('Dated artwork searches require the creation year and separate it from the title', async () => {
  const log: string[] = [];
  const fc = new FactChecker(baseConfig(), fakeFetch([
    wbSearch({ 'Four Inhabitants of Mexico City': [['Q1', 'Four Inhabitants of Mexico City']] }),
    sparql({ 'p:P170': [] }),
  ], log));
  const result = await fc.check({ question: 'Who painted Four Inhabitants of Mexico City in 1938?', answer: 'Frida Kahlo' });
  assert.equal(result.status, 'NotFound');
  assert.equal(result.sourceUrl, undefined);
  assert.ok(log.some((url) => new URL(url).searchParams.get('query')?.includes('YEAR(?created) = 1938')));
});

test('YouTube report keeps original references separate from fact-check results', async () => {
  const cfg = baseConfig();
  const file = path.join(cfg.cacheDir, 'review.csv');
  const q = { question: 'What is the colour of the sky?', answer: 'Blue' };
  const outcome = await new FactChecker(cfg, fakeFetch([])).check(q);
  assert.equal(outcome.status, 'Unsupported');
  const rows = [{ ...q, id: 1, outcome, videoId: 'abcDEF12345', importSourceUrl: 'https://example.org/a,b' }];
  writeReport(file, rows);
  const [header, row] = fs.readFileSync(file, 'utf8').split('\r\n');
  assert.ok(!header.includes('video_id') && !row.includes('example.org'));
  writeReport(file, rows, true);
  const [ytHeader, ytRow] = fs.readFileSync(file, 'utf8').split('\r\n');
  assert.equal(ytHeader, header + ',video_id,import_source_url');
  assert.equal(ytRow, row + ',abcDEF12345,"https://example.org/a,b"');
  assert.equal(outcome.sourceUrl, undefined);
});

test('Wikidata picks the best-known item of a name, and accepts a well-known namesake', async () => {
  const fc = new FactChecker(baseConfig(), fakeFetch(wikidataWorld({
    Q19882535: { name: 'The Kiss', links: 2, prop: 'P170', values: [['Q154', 'Max Ernst']] },
    Q698487: { name: 'The Kiss', links: 60, prop: 'P170', values: [['Q34661', 'Gustav Klimt']] },
    Q1124093: { name: 'The Kiss', links: 30, prop: 'P170', values: [['Q30755', 'Auguste Rodin']] },
  })));
  const klimt = await fc.check({ question: 'Who painted The Kiss?', answer: 'Gustav Klimt' });
  assert.equal(klimt.status, 'Verified', klimt.detail);
  assert.match(klimt.sourceUrl!, /Q698487/);
  const rodin = await fc.check({ question: "Which artist created the artwork 'The Kiss'?", answer: 'Auguste Rodin' });
  assert.equal(rodin.status, 'Verified', rodin.detail);
  const ernst = await fc.check({ question: "Which artist created the artwork 'The Kiss'?", answer: 'Max Ernst' });
  assert.equal(ernst.status, 'Unconfirmed', 'a little-known namesake does not confirm an answer');
  const wrong = await fc.check({ question: 'Who painted The Kiss?', answer: 'Pablo Picasso' });
  assert.equal(wrong.status, 'Disputed');
  assert.equal(wrong.sourceSays, 'Gustav Klimt');
});

test('Wikidata names kept only in "mul" are looked up, not shown as Q-ids', async () => {
  const fc = new FactChecker(baseConfig(), fakeFetch(wikidataWorld(
    { Q25188: { name: 'Inception', links: 90, prop: 'P57', values: [['Q25191']] } },
    { Q25191: ['Christopher Nolan'] },
  )));
  const r = await fc.check({ question: 'Who directed Inception?', answer: 'Christopher Nolan' });
  assert.equal(r.status, 'Verified', r.detail);
  assert.equal(r.sourceSays, 'Christopher Nolan');
});

test('the country of a city is not taken from a smaller namesake', async () => {
  const cfg = baseConfig();
  const fc = new FactChecker(cfg, fakeFetch(wikidataWorld({
    Q773853: { name: 'Venice', links: 20, prop: 'P17', values: [['Q30', 'United States']] },
    Q641: { name: 'Venice', links: 200, prop: 'P17', values: [['Q38', 'Italy']] },
    Q8646: { name: 'Hong Kong', links: 250, prop: 'P17', values: [['Q148', "People's Republic of China"]] },
  })));
  assert.equal((await fc.check({ question: 'In which country is the city of Venice?', answer: 'Italy' })).status, 'Verified');
  assert.equal((await fc.check({ question: 'In which country is the city of Hong Kong?', answer: 'China' })).status, 'Verified');
});

test('"Which country won" Eurovision asks for the winner\'s country, not the song', async () => {
  const log: string[] = [];
  const fc = new FactChecker(baseConfig(), fakeFetch(wikidataWorld({
    Q207598: { name: 'Eurovision Song Contest 1957', links: 50, prop: 'P1346', values: [['Q55', 'Netherlands']] },
  }), log));
  const r = await fc.check({ question: 'Which country won the Eurovision Song Contest in 1957?', answer: 'Netherlands' });
  assert.equal(r.status, 'Verified', r.detail);
  assert.ok(log.some((u) => decodeURIComponent(u).includes('wdt:P495')), 'asks for the country of the winning song');
});

test('MusicBrainz looks for the answer\'s recording before the covers', async () => {
  const fc = new FactChecker(baseConfig(), fakeFetch([
    [/musicbrainz\.org\/ws\/2\/recording/, (u) => /artist:"Etta James"/.test(u.searchParams.get('query') ?? '')
      ? { recordings: [{ title: 'At Last', score: 100, 'artist-credit': [{ name: 'Etta James', artist: { name: 'Etta James' } }] }] }
      : { recordings: [{ title: 'At Last', score: 100, 'artist-credit': [{ name: 'Stevie Nicks', artist: { name: 'Stevie Nicks' } }] }] }],
    wbSearch({}),
  ]));
  assert.equal((await fc.check({ question: "Which artist released 'At Last'?", answer: 'Etta James' })).status, 'Verified');
});

/* ---- Build-time rules ------------------------------------------------------------------------------- */
test('build rules: block, time-sensitive, and source outages', () => {
  const rules = baseConfig().build;
  const now = new Date('2026-12-09T12:00:00Z');
  const q = (extra: object = {}) => ({ id: 1, question: 'q', answer: 'a', status: null, checkedAt: null, manualVerifiedUntil: null, isTimeSensitive: null, ...extra });
  const o = (status: string, extra: object = {}) => ({ status, checker: 'c', source: 's', timeSensitive: false, answerVerified: status === 'Verified', ...extra }) as never;

  assert.equal(judge(o('Verified'), q(), rules, now).ok, true);
  assert.equal(judge(o('Disputed'), q(), rules, now).ok, false);
  assert.equal(judge(o('Disputed'), q({ status: 'Verified', manualVerifiedUntil: new Date('2027-01-01') }), rules, now).ok, true, 'a person confirmed it');
  for (const status of ['Unsupported', 'Unconfirmed', 'ManualCheck', 'NotFound', 'Disputed', 'Unknown']) {
    assert.equal(judge(o(status), q(), rules, now).ok, false, status);
    assert.equal(judge(o(status), q({ status: 'Verified', manualVerifiedUntil: now }), rules, now).ok, false);
  }
  assert.equal(judge(o('Unsupported', { timeSensitive: true }), q(), rules, now).ok, false, 'time-sensitive needs confirming');
  assert.equal(judge(o('ManualCheck', { timeSensitive: true }), q({ status: 'Verified', manualVerifiedUntil: new Date('2027-01-01') }), rules, now).ok, true);
  // Only current approvals and recent verified results survive an outage.
  assert.equal(judge(o('SourceError'), q({ status: 'Verified', checkedAt: new Date('2026-01-01') }), rules, now).ok, false);
  assert.equal(judge(o('SourceError'), q({ status: 'Unsupported', checkedAt: now }), rules, now).ok, false);
  const recent = new Date('2026-12-01T00:00:00Z');
  assert.equal(judge(o('SourceError'), q({ status: 'Verified', checkedAt: recent }), rules, now).ok, true);
  assert.equal(judge(o('SourceError'), q({ status: 'Disputed', checkedAt: recent }), rules, now).ok, false);
  assert.equal(judge(o('SourceError'), q(), rules, now).ok, false, 'never checked stays held');
  assert.equal(judge(o('SourceError', { timeSensitive: true }), q(), rules, now).ok, false);
  assert.equal(judge(o('SourceError'), q(), { ...rules, onSourceError: 'swap' }, now).ok, false);
});

const main = async () => {
  for (const [name, fn] of tests) {
    try {
      await fn();
      passed++;
      console.log(`  ok   ${name}`);
    } catch (err) {
      console.error(`  FAIL ${name}\n${(err as Error).stack}`);
      process.exitCode = 1;
    }
  }
  console.log(`\n${passed} of ${tests.length} passed.`);
};
main();
