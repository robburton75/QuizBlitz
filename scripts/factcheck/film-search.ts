/** Evidence for human review only. A word match cannot establish who did what. */
import { createHash } from 'node:crypto';
import { normalise } from './text';
import type { CheckInput } from './types';

export interface Film {
  title: string;
  year: number;
  cast: string[];
  genres: string[];
  href?: string | null;
  extract?: string;
}

const filler = new Set((
  'which what when how who this that these with where the and him she her its but saw for from about are ' +
  'has was gets did does had have his their they made makes all one character after before starring based ' +
  'star stars starred played plays playing play actor actress features feature film films movie directed ' +
  'sees follows named title name into whose also voice year'
).split(' '));
const terms = (s: string) => new Set(normalise(s.replace(/['’]s\b/gi, ''))
  .split(' ').filter((w) => /^[a-z]{3,}$/.test(w) && !filler.has(w)));

// Rank from question text alone, including competitors with different titles.
// Rare words carry more weight. Thresholds are filters for review, not probabilities.
export function filmSearch(films: Film[]) {
  const index = new Map<string, number[]>();
  films.forEach((f, i) => {
    for (const word of terms([f.title, ...f.cast, ...f.genres, f.extract].join(' '))) {
      const list = index.get(word);
      if (list) list.push(i);
      else index.set(word, [i]);
    }
  });

  return (question: string) => {
    if (/\b(?:not|never|except|excluding|isn't|didn't|wasn't)\b/i.test(question.replace(/’/g, "'"))) return;
    const years = question.match(/\b(?:18|19|20)\d{2}\b/g) ?? [];
    if (years.length > 1) return;
    const words = terms(question);
    const scores = new Map<number, number>();
    for (const w of words) {
      const list = index.get(w);
      if (!list) continue;
      const weight = Math.log(films.length / list.length);
      for (const i of list) {
        if (years.length && films[i].year !== Number(years[0])) continue;
        scores.set(i, (scores.get(i) ?? 0) + weight);
      }
    }
    let best = -1, top = 0, second = 0;
    for (const [i, score] of scores) {
      if (score > top) {
        second = top;
        top = score;
        best = i;
      } else if (score > second) second = score;
    }
    if (best < 0 || top < 16 || second >= top * 0.7) return;
    const film = films[best];
    if (!film.href || !film.extract || /\b(?:upcoming|unreleased)\b/i.test(film.extract)) return;
    const matched = [...words].filter((w) => index.get(w)?.includes(best));
    if (matched.length < 3) return;
    const missing = [...words].filter((w) => !matched.includes(w));
    return { film, matched, missing };
  };
}

export function filmCandidate(q: CheckInput, search: ReturnType<typeof filmSearch>) {
  const hit = search(q.question);
  if (!hit) return;
  const { film, matched, missing } = hit;
  const title = normalise(film.title);
  if (!title || title !== normalise(q.answer)) return;
  if ((' ' + normalise(q.question) + ' ').includes(' ' + title + ' ')) return;
  const optionKey = (s: string) => normalise(s).replace(/^(the|a|an) /, '');
  if (q.wrongOptions?.some((a) => optionKey(a) === optionKey(title))) return;
  return {
    id: q.id, question: q.question, answer: q.answer, wrongOptions: q.wrongOptions ?? [],
    title: film.title, year: film.year, matched, missing,
    url: 'https://en.wikipedia.org/wiki/' + film.href,
    cast: film.cast, genres: film.genres, extract: film.extract,
  };
}

// Bind review decisions to the complete original report, including row order and options.
// No question text or database IDs need to be checked into the repository.
export function firstFilmReview(text: string) {
  const data = JSON.parse(text);
  const hash = createHash('sha256').update(JSON.stringify(data)).digest('hex');
  if (hash !== '1c0476a664c31b02f5fcf5e5748ee95d56f2cbdccb9b262e926f2e79952fc4ac')
    throw new Error('Expected the original 100-row film-review.json. No other report can use these decisions.');
  return data.rows as { id: number; question: string; answer: string; wrongOptions: string[]; url: string }[];
}

// SQL totals change after the first sign-off. Only the complete ordered sample rows
// (including evidence and options) are inputs to the second review.
export function sampleFilmReview(text: string): ReturnType<typeof firstFilmReview> {
  const rows = JSON.parse(text)?.rows;
  if (!Array.isArray(rows) || createHash('sha256').update(JSON.stringify(rows)).digest('hex') !==
      '1b9d6007c8cc3f447ea6bc7dd9e7d141f19e95ca6c49c971cccba9fb7a1ec428')
    throw new Error('Expected the reviewed rows in film-sample.json. Other samples cannot use these decisions.');
  return rows;
}

// A fixed seed gives a repeatable sample independent of clue score and input order.
export function sampleRemaining<T extends { id?: number | string }>(matches: T[], reviewed: Set<number>) {
  return matches.filter((q) => !reviewed.has(Number(q.id)))
    .map((q) => ({ q, rank: createHash('sha256').update('film-remainder-1/' + q.id).digest('hex') }))
    .sort((a, b) => a.rank.localeCompare(b.rank))
    .slice(0, 100).map(({ q }) => q);
}
