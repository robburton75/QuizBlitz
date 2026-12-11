/** Comparing a question's answer with what a source says. */
import type { SourceValue } from './types';

const HONORIFICS = new Set([
  'sir', 'dame', 'lord', 'lady', 'king', 'queen', 'prince', 'princess', 'saint', 'st', 'dr', 'president', 'pope', 'emperor', 'empress', 'mr', 'mrs', 'ms',
]);

const NUMBER_WORDS: Record<string, string> = {
  zero: '0', one: '1', two: '2', three: '3', four: '4', five: '5', six: '6', seven: '7', eight: '8', nine: '9', ten: '10',
  eleven: '11', twelve: '12', thirteen: '13', fourteen: '14', fifteen: '15', sixteen: '16', seventeen: '17', eighteen: '18',
  nineteen: '19', twenty: '20',
};

/** Lower case, no accents or punctuation, "&" = "and", single spaces. */
export const normalise = (s: string): string =>
  s
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[’‘`´]/g, "'")
    .toLowerCase()
    .replace(/&/g, ' and ')
    .replace(/\broubles?\b/g, (w) => w.replace('rouble', 'ruble'))
    .replace(/'s\b/g, 's')
    .replace(/'/g, '')
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();

/** Words of a name, without a leading "the" or titles such as Sir / Queen. */
export const nameTokens = (s: string): string[] => {
  const t = normalise(s).split(' ').filter(Boolean);
  while (t.length > 1 && (t[0] === 'the' || HONORIFICS.has(t[0]))) t.shift();
  return t.map((w) => NUMBER_WORDS[w] ?? w);
};

/** Comparison key: words run together, so "J.K. Rowling", "J. K. Rowling" and "JK Rowling" are equal. */
export const key = (s: string): string => nameTokens(s).join('');

/** Variants of an answer: as written, without a bracketed part, and the bracketed part ("Russia (Siberia)"). */
export const variants = (s: string): string[] => {
  const out = new Set([s]);
  const m = s.match(/^(.*?)\s*\(([^)]*)\)\s*$/);
  if (m) {
    out.add(m[1]);
    out.add(m[2]);
  }
  for (const part of s.split(/\s*(?:\/| or )\s*/i)) if (part.trim()) out.add(part.trim());
  return [...out].filter((v) => key(v).length > 0);
};

/** Names that mean the same country or place, whatever a source calls it. Keys as produced by key(). */
const SAME_AS: string[][] = [
  ['china', 'peoplesrepublicofchina', 'prc', 'prchina', 'mainlandchina'],
  ['taiwan', 'republicofchina'],
  ['unitedstates', 'unitedstatesofamerica', 'usa', 'us', 'america'],
  ['unitedkingdom', 'uk', 'unitedkingdomofgreatbritainandnorthernireland', 'greatbritain', 'britain'],
  ['netherlands', 'holland', 'kingdomofthenetherlands'],
  ['czechrepublic', 'czechia'],
  ['ireland', 'republicofireland'],
  ['russia', 'russianfederation'],
  ['southkorea', 'republicofkorea', 'korea'],
  ['northkorea', 'democraticpeoplesrepublicofkorea', 'dprk'],
  ['ivorycoast', 'cotedivoire'],
  ['eswatini', 'swaziland'],
  ['myanmar', 'burma'],
  ['turkey', 'turkiye'],
  ['macau', 'macao'],
  ['vietnam', 'socialistrepublicofvietnam'],
  ['germany', 'westgermany', 'federalrepublicofgermany'],
  ['capeverde', 'caboverde'],
  ['eastcaribbeandollar', 'easterncaribbeandollar'],
  ['easttimor', 'timorleste'],
  ['northmacedonia', 'macedonia'],
  ['democraticrepublicofthecongo', 'drcongo', 'drc', 'congokinshasa'],
  ['republicofthecongo', 'congo', 'congobrazzaville'],
];
const SAME: Map<string, number> = new Map(SAME_AS.flatMap((g, i) => g.map((k) => [k, i] as [string, number])));

/** Parts of the United Kingdom: an answer of "Scotland" agrees with a source that says "United Kingdom". */
const UK_PARTS = new Set(['england', 'scotland', 'wales', 'northernireland']);

/** "Germany men's national association football team" -> "Germany"; "Australia national cricket team" -> "Australia". */
const teamCountry = (label: string): string | null => {
  const m = label.match(/^(.+?)\s+(?:(?:men'?s|women'?s|national|association|under-\d+|u\d+)\s+)*(?:national\s+)?(?:(?:association\s+)?(?:football|soccer|cricket|rugby union|rugby league|rugby|basketball|hockey|ice hockey|field hockey|volleyball|handball|baseball|netball|water polo)\s+)?team$/i);
  return m && /national/i.test(label) ? m[1] : null;
};

const allLabels = (v: SourceValue) => {
  const out = [v.label, ...(v.aliases ?? [])].filter(Boolean);
  const team = teamCountry(v.label);
  if (team) out.push(team);
  return out;
};

const yearOf = (s: string): number | null => {
  const m = s.match(/-?\b\d{1,4}\b/);
  return m ? Number(m[0]) : null;
};

const numberOf = (s: string): number | null => {
  const t = normalise(s).replace(/ /g, '');
  if (NUMBER_WORDS[t]) return Number(NUMBER_WORDS[t]);
  const n = Number(s.replace(/[, ]/g, ''));
  return Number.isFinite(n) ? n : null;
};

/** Edit distance, stopping early once it passes `max`. */
const editDistance = (a: string, b: string, max: number): number => {
  if (Math.abs(a.length - b.length) > max) return max + 1;
  let prev = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    let best = i;
    for (let j = 1; j <= b.length; j++) {
      cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      best = Math.min(best, cur[j]);
    }
    if (best > max) return max + 1;
    prev = cur;
  }
  return prev[b.length];
};

/**
 * Spelling variants of a long name: "Jayawardenapura" / "Jayawardenepura", "Billie Eilish" / "Billie Eillish",
 * "East Caribbean dollar" / "Eastern Caribbean dollar". Short names never: "Gambia" is not "Zambia".
 */
const nearlyEqual = (a: string, b: string) => {
  const n = Math.min(a.length, b.length);
  const max = n >= 14 ? 2 : n >= 8 ? 1 : 0;
  return max > 0 && editDistance(a, b, max) <= max;
};

/**
 * Loose: one name's words are all in the other ("Red Bull" / "Red Bull Racing", "Rowling" / "J. K. Rowling"),
 * as long as the shorter one is a real word and not much shorter. Only for people and teams.
 */
const looseEqual = (a: string, b: string) => {
  const ta = nameTokens(a);
  const tb = nameTokens(b);
  if (!ta.length || !tb.length) return false;
  const [short, long] = ta.length <= tb.length ? [ta, tb] : [tb, ta];
  if (short.join('').length < 4 || long.length - short.length > 2) return false;
  // Initials: "j k rowling" ~ "joanne rowling" is not attempted; surnames must match.
  if (short[short.length - 1] !== long[long.length - 1] && !long.join(' ').includes(short.join(' '))) return false;
  return short.every((w) => long.includes(w));
};

export type MatchMode = 'strict' | 'loose' | 'number' | 'year';

/** Names joined in one answer: "Trey Parker and Matt Stone", "Mark Ronson featuring Bruno Mars", "Tanel Padar, Dave Benton and 2XL". */
export const parts = (s: string): string[] =>
  s
    .split(/\s*(?:,|\band\b|&|\bfeaturing\b|\bfeat\.?|\bft\.?)\s*/i)
    .map((p) => p.trim())
    .filter((p) => key(p).length > 0);

/**
 * True if the answer matches any of the values.
 *  broad (default true): also accept spelling variants, a part of the UK for "United Kingdom", and for people any
 *  one name of a duo ("Gilbert and Sullivan" when the source names Sullivan). The check that a WRONG option is not
 *  also right uses broad = false, so it only flags exact agreement.
 */
export const matches = (answer: string, values: SourceValue[], mode: MatchMode, broad = true): boolean => {
  if (mode === 'number' || mode === 'year') {
    const parse = mode === 'year' ? yearOf : numberOf;
    const a = parse(answer);
    if (a === null) return false;
    return values.some((v) => allLabels(v).some((l) => parse(l) === a));
  }
  const labels = values.flatMap(allLabels);
  const labelKeys = labels.map(key);
  const one = (a: string) => {
    const k = key(a);
    if (!k) return false;
    return labels.some((label, i) => {
      const lk = labelKeys[i];
      if (k === lk) return true;
      if (SAME.has(k) && SAME.get(k) === SAME.get(lk)) return true;
      if (mode === 'loose' && looseEqual(a, label)) return true;
      if (!broad) return false;
      if (nearlyEqual(k, lk)) return true;
      if (UK_PARTS.has(k) && SAME.get(lk) === SAME.get('unitedkingdom')) return true;
      return false;
    });
  };
  const answers = variants(answer);
  if (answers.some(one)) return true;
  // Several names in one answer.
  const ps = parts(answer);
  if (ps.length > 1) {
    if (ps.every(one)) return true; // "English and French", "Trey Parker and Matt Stone"
    if (broad && mode === 'loose' && ps.some(one)) return true; // "Gilbert and Sullivan", "Mark Ronson ft. Bruno Mars"
  }
  // "The Duffer Brothers" when the source names Matt Duffer and Ross Duffer.
  const family = normalise(answer).match(/^(?:the )?([a-z]+) (?:brothers|sisters|twins|family)$/);
  if (broad && mode === 'loose' && family) return labels.some((l) => nameTokens(l).slice(-1)[0] === family[1]);
  return false;
};

/** "Canberra" / "Pretoria, Cape Town or Bloemfontein" for messages. */
export const describe = (values: SourceValue[], max = 5): string => {
  const labels = [...new Set(values.map((v) => v.label))];
  if (!labels.length) return '';
  const shown = labels.slice(0, max);
  const more = labels.length > max ? ` (+${labels.length - max} more)` : '';
  return shown.length === 1 ? shown[0] + more : `${shown.slice(0, -1).join(', ')} or ${shown[shown.length - 1]}${more}`;
};

/** Removes quotes around a title. */
export const unquote = (s: string) =>
  s
    .trim()
    .replace(/^['"‘’“”]+|['"‘’“”]+$/g, '')
    .trim();

/** Question text tidied for pattern matching: straight quotes, one trailing "?", single spaces. */
export const tidyQuestion = (q: string) =>
  q
    .replace(/[‘’]/g, "'")
    .replace(/[“”]/g, '"')
    .replace(/\s+/g, ' ')
    .replace(/\?+\s*$/, '')
    .trim();
