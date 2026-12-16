/**
 * Recognises what a question asserts from its wording and turns it into lookups. Each rule returns the claims
 * to try in order (a primary source and fall-backs); a question no rule recognises is "Unsupported".
 *
 * To support a new kind of question, add a rule here and a test in scripts/factcheck/test.ts.
 */
import { fitsMissingVowels, isAnagram, arithmetic, numericAnswer } from './sources/local';
import type { Jolpica } from './sources/jolpica';
import type { MusicBrainz } from './sources/musicbrainz';
import type { Omdb } from './sources/omdb';
import type { RestCountries } from './sources/restcountries';
import type { Tmdb } from './sources/tmdb';
import { TYPES, type Wikidata } from './sources/wikidata';
import { tidyQuestion, unquote } from './text';
import type { CheckInput, Claim, Lookup } from './types';

export interface Sources {
  wikidata?: Wikidata;
  musicbrainz?: MusicBrainz;
  tmdb?: Tmdb;
  omdb?: Omdb;
  restcountries?: RestCountries;
  jolpica?: Jolpica;
}

type Rule = (q: string, input: CheckInput, s: Sources) => Claim[] | null;

const LOCAL = 'Local calculation';
const local = (checker: string, lookup: () => Lookup, match: Claim['match'] = 'strict', exclusive = true): Claim => ({
  checker,
  source: LOCAL,
  lookup: async () => lookup(),
  match,
  onMismatch: 'Disputed',
  exclusive,
});

/** Placeholder so a puzzle no option solves reads as a mismatch, not as "no data". Never matches an answer. */
const orNone = (fits: string[]) => (fits.length ? fits.map((label) => ({ label })) : [{ label: '(no option fits the puzzle)' }]);

/** A title in quotes, or the rest of the text. */
const TITLE = `['"](.+?)['"]|(.+?)`;
const title = (m: RegExpMatchArray, i: number) => unquote(m[i] ?? m[i + 1] ?? '');

const wd = (
  s: Sources,
  checker: string,
  opts: Parameters<Wikidata['valuesOf']>[0],
  match: Claim['match'],
  onMismatch: Claim['onMismatch'],
  exclusive: boolean,
): Claim[] =>
  s.wikidata
    ? [{ checker: `wikidata:${checker}`, source: 'Wikidata', lookup: () => s.wikidata!.valuesOf(opts), match, onMismatch, exclusive, timeSensitive: opts.timeSensitive }]
    : [];

const countryFact = (s: Sources, country: string, fact: 'capital' | 'currency' | 'language', prop: string): Claim[] => {
  const strictness: Pick<Claim, 'onMismatch' | 'exclusive'> =
    fact === 'capital' ? { onMismatch: 'Disputed', exclusive: true } : { onMismatch: 'Unconfirmed', exclusive: false };
  // "Kwacha" is the "Zambian kwacha": currencies are matched like names, on their last word.
  const match: Claim['match'] = fact === 'currency' ? 'loose' : 'strict';
  return [
    ...wd(s, fact, { name: country, prop, types: TYPES.country, current: true }, match, strictness.onMismatch, strictness.exclusive),
    ...(s.restcountries
      ? [{ checker: `restcountries:${fact}`, source: 'REST Countries', lookup: () => s.restcountries!.fact(country, fact), match, ...strictness }]
      : []),
  ];
};

const RULES: Rule[] = [
  /* ---- Worked out locally ------------------------------------------------------------------------ */
  (q, input) => {
    const v = arithmetic(q);
    if (v === null || numericAnswer(input.answer) === null) return null;
    const close = (a: string) => {
      const n = numericAnswer(a);
      return n !== null && Math.abs(n - v) <= Math.max(1e-6, Math.abs(v) * 0.005);
    };
    return [
      local('local:arithmetic', () => {
        const right = [input.answer, ...(input.wrongOptions ?? [])].filter(close);
        return { values: (right.length ? right : [String(+v.toFixed(6))]).map((label) => ({ label })), subject: q };
      }),
    ];
  },
  (q, input) => {
    const m = q.match(/^which (.+?) is an anagram of ['"]?(.+?)['"]?$/i);
    if (!m) return null;
    const puzzle = m[2];
    return [
      local('local:anagram', () => ({
        values: orNone([input.answer, ...(input.wrongOptions ?? [])].filter((a) => isAnagram(a, puzzle))),
        subject: `anagram of ${puzzle}`,
      })),
    ];
  },
  (q, input) => {
    const m = q.match(/with (?:its|the|all) vowels removed:?\s*['"]?([A-Za-z ]+?)['"]?$/i);
    if (!m) return null;
    const puzzle = m[1];
    return [
      local('local:missing-vowels', () => ({
        values: orNone([input.answer, ...(input.wrongOptions ?? [])].filter((a) => fitsMissingVowels(puzzle, a))),
        subject: puzzle,
      })),
    ];
  },

  /* ---- Countries --------------------------------------------------------------------------------- */
  (q, _i, s) => {
    const m = q.match(/^(?:what|which city) is the capital(?: city)? of (?:the )?(.+?)(?:, (.+))?$/i);
    if (!m) return null;
    if (m[2]) return wd(s, 'capital', { name: m[1], prop: 'P36', within: m[2], current: true }, 'strict', 'Disputed', true);
    return countryFact(s, m[1], 'capital', 'P36');
  },
  (q, _i, s) => {
    const m = q.match(/^(.+?) is the capital(?: city)? of which (?:country|nation|state)$/i);
    return m ? wd(s, 'capital-of', { name: unquote(m[1]), prop: 'P1376', current: true }, 'strict', 'Unconfirmed', true) : null;
  },
  (q, _i, s) => {
    const m = q.match(/^what (?:currency is (?:used|spent) in|is the (?:official |national )?currency (?:of|used in)) (?:the )?(.+)$/i);
    return m ? countryFact(s, m[1], 'currency', 'P38') : null;
  },
  (q, _i, s) => {
    const m = q.match(
      /^(?:what is the (?:primary|main|official|national|most widely spoken) language (?:spoken )?(?:of|in)|what language is (?:primarily |mainly |mostly )?spoken in|what is the language of|name the (?:official|primary|main) language (?:of|in)) (?:the )?(.+)$/i,
    );
    return m ? countryFact(s, m[1], 'language', 'P37') : null;
  },
  (q, _i, s) => {
    const city = q.match(/^in which country (?:is|are) (?:the )?(?:city|town|port) (?:of )?(.+)$/i);
    if (city) return wd(s, 'country', { name: unquote(city[1]), prop: 'P17', current: true, subclassOf: TYPES.settlement }, 'strict', 'Disputed', true);
    const m =
      q.match(/^in which country (?:is|are) (?:the )?(?:island|region|province) of (.+)$/i) ??
      q.match(/^to which country does (?:the )?(?:island|territory|region|archipelago)(?: of)? (.+?) belong$/i);
    return m ? wd(s, 'country', { name: unquote(m[1]), prop: 'P17', current: true }, 'strict', 'Disputed', true) : null;
  },
  (q, _i, s) => {
    const m = q.match(/^in which country (?:is|are) (?:the )?(.+?)(?: located| found| situated)?$/i);
    return m ? wd(s, 'country', { name: unquote(m[1]), prop: 'P17', current: true }, 'strict', 'Unconfirmed', false) : null;
  },
  (q, _i, s) => {
    const m =
      q.match(/^(?:from which|which) country does (?:the )?(?:dish|food|drink|cheese|dog breed|breed|cocktail)? ?['"]?(.+?)['"]? (?:come from|originate(?: from)?)$/i) ??
      q.match(/^in which country did (?:the )?(.+?) (?:dog breed |breed |dish )?originate$/i);
    return m ? wd(s, 'origin', { name: unquote(m[1]), prop: 'P495' }, 'strict', 'Unconfirmed', false) : null;
  },
  (q, _i, s) => {
    const m = q.match(/^what is the (?:highest|tallest) (?:mountain|peak|point) (?:in|of) (?:the )?([^,]+)/i);
    return m ? wd(s, 'highest-point', { name: m[1], prop: 'P610' }, 'strict', 'Unconfirmed', false) : null;
  },

  /* ---- Science ----------------------------------------------------------------------------------- */
  (q, _i, s) => {
    const m = q.match(/^(?:what|name|which) is the (?:chemical )?symbol (?:for|of) (?:the element )?(.+)$/i);
    return m ? wd(s, 'element-symbol', { name: m[1], prop: 'P246', types: TYPES.element }, 'strict', 'Disputed', true) : null;
  },
  (q, _i, s) => {
    const m = q.match(/^(?:which|what) (?:chemical )?element has the (?:chemical )?symbol ['"]?([A-Za-z]{1,3})['"]?$/i);
    if (!m || !s.wikidata) return m ? [] : null;
    const symbol = m[1][0].toUpperCase() + m[1].slice(1).toLowerCase();
    return [{ checker: 'wikidata:element-by-symbol', source: 'Wikidata', lookup: () => s.wikidata!.itemsWith({ prop: 'P246', value: symbol, types: TYPES.element }), match: 'strict', onMismatch: 'Disputed', exclusive: true }];
  },
  (q, _i, s) => {
    const m = q.match(/^what is the atomic number of (?:the element )?(.+)$/i);
    return m ? wd(s, 'atomic-number', { name: m[1], prop: 'P1086', types: TYPES.element }, 'number', 'Disputed', true) : null;
  },
  (q, _i, s) => {
    const m = q.match(/^(?:which|what) (?:chemical )?element has (?:the )?atomic number (\d+)$/i);
    if (!m || !s.wikidata) return m ? [] : null;
    return [{ checker: 'wikidata:element-by-number', source: 'Wikidata', lookup: () => s.wikidata!.itemsWith({ prop: 'P1086', value: m[1], types: TYPES.element, numeric: true }), match: 'strict', onMismatch: 'Disputed', exclusive: true }];
  },
  (q, _i, s) => {
    const m = q.match(/^(?:who|which scientist|which inventor|name the scientist who|name the person who|name the inventor who|who is credited with) (discovered|invented|discovering|inventing) (?:the )?(.+)$/i);
    return m ? wd(s, /^invent/i.test(m[1]) ? 'inventor' : 'discoverer', { name: unquote(m[2]), prop: 'P61' }, 'loose', 'Unconfirmed', false) : null;
  },

  /* ---- Formula 1 (before the general "who won" rules) -------------------------------------------- */
  (q, _i, s) => {
    if (!/formula (?:1|one)/i.test(q) || !/champion/i.test(q)) return null;
    const m = q.match(/^(?:which (?:driver|team|constructor)|who|name the (?:person|driver|team)(?: who)?) won the (?:first )?(?:(\d{4}) )?formula (?:1|one) (?:world )?(drivers'?|constructors'?)? ?(?:world )?championship(?: in (\d{4}))?$/i);
    if (!m) return null;
    const year = Number(m[1] ?? m[3]);
    if (!year) return null;
    const kind = /constructor/i.test(m[2] ?? '') || /^which (?:team|constructor)/i.test(q) ? 'constructors' : 'drivers';
    return s.jolpica
      ? [{ checker: `jolpica:${kind}-champion`, source: 'Jolpica F1', lookup: () => s.jolpica!.champion(year, kind), match: 'loose', onMismatch: 'Disputed', exclusive: true }]
      : [];
  },
  (q, _i, s) => {
    const m = q.match(/^how many formula (?:1|one) (?:world )?(?:drivers'? )?(?:world )?championships (?:did|has) (.+?) (?:win|won)$/i);
    if (!m) return null;
    return s.jolpica
      ? [{ checker: 'jolpica:title-count', source: 'Jolpica F1', lookup: () => s.jolpica!.titleCount(m[1]), match: 'number', onMismatch: 'Disputed', exclusive: true, timeSensitive: true }]
      : [];
  },

  /* ---- Awards and events ------------------------------------------------------------------------- */
  (q, _i, s) => {
    const m = q.match(/^(?:which film|what film|who) won the (?:oscar|academy award) for (best [a-z' ]+?) (?:at the (\d{4}) (?:academy awards|oscars)(?: ceremony)?|in (\d{4}))$/i);
    if (!m || !s.wikidata) return m ? [] : null;
    const award = `Academy Award for ${m[1].replace(/\b\w/g, (c) => c.toUpperCase()).replace(/\bIn\b/g, 'in').replace(/\bA\b/g, 'a')}`;
    const ceremony = m[2] ? Number(m[2]) : null;
    const year = Number(m[3]);
    const lookup = async () => {
      if (ceremony) {
        const r = await s.wikidata!.awardWinners(award, [ceremony]);
        return r.values.length ? r : s.wikidata!.awardWinners(award, [ceremony - 1]);
      }
      return s.wikidata!.awardWinners(award, [year, year + 1]);
    };
    return [{ checker: 'wikidata:oscar', source: 'Wikidata', lookup, match: /film/i.test(q) ? 'strict' : 'loose', onMismatch: 'Disputed', exclusive: !!ceremony }];
  },
  (q, _i, s) => {
    const m = q.match(/^(?:who|which player|name the player who) won the (men's|women's) singles(?: title)? at (wimbledon|the (?:us|french|australian) open) in (\d{4})$/i);
    if (!m) return null;
    const event = /wimbledon/i.test(m[2]) ? 'Wimbledon Championships' : m[2].replace(/^the /i, '').replace(/\b(us|french|australian|open)\b/gi, (w) => (w.toLowerCase() === 'us' ? 'US' : w[0].toUpperCase() + w.slice(1).toLowerCase()));
    const gender = m[1].toLowerCase() === "men's" ? "Men's" : "Women's";
    return wd(s, 'tennis-winner', { name: `${m[3]} ${event} – ${gender} singles`, prop: 'P1346' }, 'loose', 'Disputed', true);
  },
  (q, _i, s) => {
    const m = q.match(/^(?:which team|who|which franchise) won (super bowl [ivxlc\d]+)(?: \(\d{4}\))?$/i);
    return m ? wd(s, 'event-winner', { name: m[1].replace(/^super bowl/i, 'Super Bowl'), prop: 'P1346' }, 'loose', 'Disputed', true) : null;
  },
  (q, _i, s) => {
    const m =
      q.match(/^(?:who|which (?:team|country|nation|player|club|driver|person|song|film|book|novel|artist)|name the (?:person|team|country|player|club)(?: who| that)?) won the (?:men's |women's )?(.+?) in (\d{4})$/i) ??
      q.match(/^(?:who|which (?:team|country|nation|player|club|driver|person)|name the (?:person|team|country|player|club)(?: who| that)?) won the (\d{4}) (.+)$/i);
    if (!m || !s.wikidata) return m ? [] : null;
    const [raw, year] = /^\d{4}$/.test(m[1]) ? [m[2], Number(m[1])] : [m[1], Number(m[2])];
    let name = raw
      .replace(/^emmy (?:award )?for /i, 'Primetime Emmy Award for ')
      .replace(/^golden globe (?:award )?for /i, 'Golden Globe Award for ')
      .replace(/^bafta (?:award )?for /i, 'BAFTA Award for ')
      .replace(/^grammy (?:award )?for /i, 'Grammy Award for ')
      .replace(/^(?:oscar|academy award) for /i, 'Academy Award for ');
    if (/^which (?:novel|book)/i.test(q) && /^pulitzer prize$/i.test(name)) name = 'Pulitzer Prize for Fiction';
    const editions = [`${year} ${name}`, `${name} ${year}`];
    // "Which country won Eurovision 1957?": the edition's winner is a song (or a team): take its country.
    // An award given to the winning song or person says nothing about the country, so it is not asked.
    if (/^which (?:country|nation)/i.test(q))
      return wd(s, 'event-winner', { name: editions, prop: 'P1346', expand: 'country' }, 'strict', 'Disputed', false);
    if (/^which song/i.test(q)) return wd(s, 'event-winner', { name: editions, prop: 'P1346' }, 'strict', 'Unconfirmed', false);
    return [
      { checker: 'wikidata:award', source: 'Wikidata', lookup: () => s.wikidata!.awardWinners(name, [year]), match: 'loose', onMismatch: 'Disputed', exclusive: true },
      ...wd(s, 'event-winner', { name: editions, prop: 'P1346' }, 'loose', 'Unconfirmed', false),
    ];
  },

  /* ---- Books, art, music, film ------------------------------------------------------------------- */
  (q, input, s) => {
    if (/music/i.test(input.category ?? '')) return null; // "Who wrote 'Yesterday'?" is about a song: see the music rule
    const m = q.match(new RegExp(`^(?:who wrote|who is the author of|who was the author of|name the author of|which author wrote|who penned) (?:the (?:novel|book|play|poem|short story|story|novella|series) )?(?:${TITLE})$`, 'i'));
    if (!m) return null;
    // A TV show has writers (screenwriter P58) and creators, not an author.
    const tv = /tele|tv/i.test(`${input.category ?? ''} ${input.subCategory ?? ''}`);
    return wd(s, 'author', { name: title(m, 1), prop: tv ? 'P58|P170|P50' : 'P50' }, 'loose', 'Disputed', true);
  },
  (q, _i, s) => {
    const m = q.match(new RegExp(`^who composed (?:the )?(?:opera |symphony |ballet |piece |music for |work )?(?:${TITLE})$`, 'i'));
    return m ? wd(s, 'composer', { name: title(m, 1), prop: 'P86' }, 'loose', 'Disputed', true) : null;
  },
  (q, _i, s) => {
    const m = q.match(new RegExp(`^(?:which artist|who|which painter|name the artist who) (?:created|painted|sculpted|made) (?:the (?:painting|artwork|sculpture|work|mural|fresco) )?(?:${TITLE})(?: in (\\d{4}))?$`, 'i'));
    return m ? wd(s, 'creator', { name: title(m, 1), prop: 'P170', createdIn: Number(m[3]) || undefined }, 'loose', 'Disputed', true) : null;
  },
  (q, _i, s) => {
    const m = q.match(new RegExp(`^who directed (?:the )?(?:(\\d{4}) )?(?:film |movie )?(?:${TITLE})(?: \\((\\d{4})\\))?$`, 'i'));
    if (!m) return null;
    const name = title(m, 2);
    const year = Number(m[1] ?? m[4]) || undefined;
    return [
      ...wd(s, 'director', { name, prop: 'P57', year }, 'loose', 'Disputed', true),
      ...(s.omdb ? [{ checker: 'omdb:director', source: 'OMDb', lookup: () => s.omdb!.field(name, 'Director', year), match: 'loose' as const, onMismatch: 'Disputed' as const, exclusive: true }] : []),
    ];
  },
  (q, _i, s) => {
    const m =
      q.match(new RegExp(`^in (?:which|what) year was (?:the )?(film|movie|novel|book|album|song|single|play|tv series|series|show|poem)? ?(?:${TITLE}) (?:first )?(?:released|published|premiered|written|first shown|first aired|first performed)$`, 'i')) ??
      q.match(new RegExp(`^(?:name the year|what year|which year|in which year|in what year) (?:was|did) (?:the )?(film|movie|novel|book|album|song|play)? ?(?:${TITLE}) (?:first )?(?:released|published|premiered?|come out)$`, 'i'));
    if (!m) return null;
    const name = title(m, 2);
    const film = /film|movie/i.test(m[1] ?? '');
    return [
      ...wd(s, 'publication-year', { name, prop: 'P577' }, 'year', 'Unconfirmed', true),
      ...(film && s.omdb ? [{ checker: 'omdb:year', source: 'OMDb', lookup: () => s.omdb!.field(name, 'Year'), match: 'year' as const, onMismatch: 'Unconfirmed' as const, exclusive: true }] : []),
    ];
  },
  (q, _i, s) => {
    const m = q.match(/^(?:name the year|in (?:which|what) year|what year) (?:did|was) (?:the )?(.+?) (occur|happen|take place|begin|start|end|break out|sink|open|founded|established|signed|built|completed)$/i);
    if (!m) return null;
    const verb = m[2].toLowerCase();
    const props = verb === 'end' ? ['P582'] : ['begin', 'start', 'break out'].includes(verb) ? ['P580', 'P571'] : ['founded', 'established', 'built', 'completed', 'open'].includes(verb) ? ['P571', 'P1619'] : ['P585', 'P580', 'P571'];
    return props.flatMap((prop) => wd(s, 'event-year', { name: unquote(m[1]), prop }, 'year', 'Unconfirmed', true));
  },
  (q, _i, s) => {
    const m = q.match(/^(?:name the birth year of|in (?:which|what) year was) (.+?) born$/i);
    return m ? wd(s, 'birth-year', { name: unquote(m[1]), prop: 'P569', types: ['Q5'] }, 'year', 'Disputed', true) : null;
  },
  (q, _i, s) => {
    const m =
      q.match(/^in which (book|novel|play|tv series|tv show|series|show|film|sitcom) does (?:the )?(?:character )?(.+?) (?:appear|feature)$/i) ??
      q.match(/^which (book|novel|play|tv series|tv show|series|show|film|sitcom) (?:features|has) (?:the )?(?:a )?(?:character|detective|hero|villain)(?: called| named)? (.+)$/i);
    return m ? wd(s, 'appears-in', { name: unquote(m[2]), prop: 'P1441' }, 'loose', 'Unconfirmed', false) : null;
  },
  (q, input, s) => {
    const m = q.match(/^(?:who|which actor|which actress|name the actor|name the actress|name the actor or actress)(?: who)? (?:plays|played|portrays|portrayed|starred as|stars as|voiced|voices) (?:the character )?(.+?) in (?:the )?(?:(\d{4}) )?(film|movie|tv series|tv show|series|show|sitcom|soap|films)? ?['"]?(.+?)['"]?$/i);
    if (!m) return null;
    // Remove descriptive clues outside quoted role names before asking either cast provider.
    const character = unquote(m[1].replace(/, (?:the |an? )[^,]+,$/i, '').replace(/^drag racer (?=[A-Z])/, ''));
    const work = unquote(m[4]).replace(/ (?:films|movies|series)$/i, '');
    const tv = /series|show|sitcom|soap/i.test(m[3] ?? '') || /tele|tv/i.test(input.category ?? '');
    const year = Number(m[2]) || undefined;
    return [
      ...(s.tmdb ? [{ checker: 'tmdb:cast', source: 'TMDb', lookup: () => s.tmdb!.actorsFor(character, work, tv, year), match: 'loose' as const, onMismatch: 'Unconfirmed' as const, exclusive: false }] : []),
      ...(s.wikidata ? [{ checker: 'wikidata:cast', source: 'Wikidata', lookup: () => s.wikidata!.castFor(character, work, year), match: 'loose' as const, onMismatch: 'Unconfirmed' as const, exclusive: false }] : []),
    ];
  },
  (q, input, s) => {
    const m = q.match(/^(?:which artist or band|which artist|which band|which group|which singer|who) (?:had a (?:(\d{4}) )?hit with|released|sings|sang|performs|performed|recorded|is known for|had a hit with|wrote)(?: the (song|single|album|track))? ['"](.+?)['"](?: in (\d{4})|, the (\d{4}) .*)?$/i);
    if (!m) return null;
    if (/wrote/i.test(q) && !/music/i.test(input.category ?? '')) return null;
    const kind = /album/i.test(m[2] ?? '') ? 'album' : 'song';
    const name = m[3];
    const year = Number(m[1] ?? m[4] ?? m[5]) || undefined;
    return [
      ...(s.musicbrainz ? [{ checker: `musicbrainz:${kind}`, source: 'MusicBrainz', lookup: () => s.musicbrainz!.artistsOf(name, kind, year, input.answer), match: 'loose' as const, onMismatch: 'Unconfirmed' as const, exclusive: false }] : []),
      ...wd(s, `performer`, { name, prop: 'P175', year }, 'loose', 'Unconfirmed', false),
    ];
  },
];

/** The claims to check for a question (empty: no rule recognises it, or the sources it needs are turned off). */
export const extractClaims = (input: CheckInput, sources: Sources): { claims: Claim[]; recognised: boolean } => {
  const q = tidyQuestion(input.question);
  for (const rule of RULES) {
    const claims = rule(q, input, sources);
    if (claims) return { claims, recognised: true };
  }
  return { claims: [], recognised: false };
};
