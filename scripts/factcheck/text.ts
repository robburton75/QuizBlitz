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

const allLabels = (v: SourceValue) => [v.label, ...(v.aliases ?? [])].filter(Boolean);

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

/** True if the answer matches any of the values. */
export const matches = (answer: string, values: SourceValue[], mode: MatchMode): boolean => {
  if (mode === 'number' || mode === 'year') {
    const parse = mode === 'year' ? yearOf : numberOf;
    const a = parse(answer);
    if (a === null) return false;
    return values.some((v) => allLabels(v).some((l) => parse(l) === a));
  }
  const answers = variants(answer);
  return values.some((v) =>
    allLabels(v).some((label) =>
      answers.some((a) => key(a) === key(label) || (mode === 'loose' && looseEqual(a, label))),
    ),
  );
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
