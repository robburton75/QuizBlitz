/** Find evidence from the question alone. A match is a lead for review, never a verdict. */
import { matches, normalise } from './text';
import type { CheckInput } from './types';

export interface Book {
  page: string;
  title: string;
  author: string;
  date: string;
  plot: string;
}

const stop = new Set((
  'which what who whose where when with from this that there about through into their they these them ' +
  'him her his she the and for but also how was are has had its does did have one two first other title titled ' +
  'name book novel story short novella tale author writer written wrote work published publication year ' +
  'called named set character main features follows centres tells series fiction protagonist'
).split(' '));
const clues = (text: string) => new Set(normalise(text.replace(/['’]s\b/gi, ''))
  .split(' ').filter((w) => w.length >= 3 && !stop.has(w)));
const contains = (text: string, phrase: string) => (' ' + text + ' ').includes(' ' + phrase + ' ');
const evidence = ({ page, title, author, date }: Book) => ({
  title, author, date, url: 'https://en.wikipedia.org/?curid=' + page,
});

function add(index: Map<string, Book[]>, key: string, book: Book) {
  const group = index.get(key);
  if (group) group.push(book);
  else index.set(key, [book]);
}

export function bookSearch(books: Book[]) {
  const plots = new Map<string, Book[]>();
  const titles = new Map<string, Book[]>();
  const authors = new Map<string, Book[]>();
  const names = new Map<Book, string>();
  for (const b of books) {
    // Do not count an author twice just because the summary repeats their name.
    const name = clues(b.author);
    for (const term of clues(b.plot)) if (!name.has(term)) add(plots, term, b);
    // Index the main title too, retaining collisions with other works.
    for (const title of new Set([normalise(b.title), normalise(b.title.split(':')[0])]))
      if (title) add(titles, title, b);
    const fullName = normalise(b.author);
    names.set(b, fullName);
    const surname = fullName.split(' ').pop()!;
    if (surname.length >= 3) add(authors, surname, b);
  }

  function byWork(q: string) {
    const words = q.split(' ');
    const works = new Set<Book>();
    // Prefer the longest complete phrase over overlapping shorter titles.
    for (let i = 0; i < words.length; i++) {
      for (let end = Math.min(words.length, i + 12); end > i; end--) {
        const phrase = words.slice(i, end).join(' ');
        const group = titles.get(phrase);
        if (!group || phrase.length < 6 || !clues(phrase).size) continue;
        if (group.length !== 1 || !group[0].author) return;
        works.add(group[0]);
        i = end - 1;
        break;
      }
    }
    const list = [...works];
    if (!list.length || new Set(list.map((b) => normalise(b.author))).size !== 1) return;
    // A lone common word can match incidental prose.
    if (list.length === 1 && !normalise(list[0].title.split(':')[0]).includes(' ')) return;
    return { kind: 'Author', matched: undefined, expected: list[0].author, sources: list.map(evidence) };
  }

  function byPlot(q: string, terms: Set<string>) {
    // Only a date introducing the work is a publication constraint. A plot may mention other years.
    const year = q.match(/^(?:in )?(?:which|what) ((?:1[0-9]|20)\d{2})\b/)?.[1];
    const scores = new Map<Book, number>();
    const named = new Set<string>();
    for (const term of terms) {
      for (const b of authors.get(term) ?? []) {
        const author = names.get(b)!;
        const precedesType = ['novel', 'story', 'book', 'novella', 'play', 'poem']
          .some((type) => contains(q, author + ' ' + type));
        if (author.includes(' ') && (contains(q, 'by ' + author) || precedesType)) named.add(author);
        scores.set(b, contains(q, author) ? 11 : 6);
      }
    }
    if (named.size > 1) return;
    // Rank the remaining clues by rarity within this catalogue.
    for (const term of terms) {
      const group = plots.get(term);
      if (!group || group.length > books.length / 5) continue;
      const weight = Math.log(books.length / group.length);
      for (const b of group) scores.set(b, (scores.get(b) ?? 0) + weight);
    }
    let best: Book | undefined;
    let top = 0, second = 0;
    for (const [b, score] of scores) {
      if (named.size && !named.has(names.get(b)!)) continue;
      if (year && !b.date.startsWith(year)) continue;
      if (score > top) {
        second = top;
        top = score;
        best = b;
      } else second = Math.max(second, score);
    }
    if (!best || top < 13 || second >= top * 0.80) return;
    const plot = clues(best.plot);
    const author = clues(best.author);
    const matched = [...terms].filter((w) => plot.has(w) && !author.has(w) && w !== year);
    if (!matched.length || (matched.length < 2 && ![...terms].some((w) => author.has(w)))) return;
    return { kind: 'Title', expected: best.title, sources: [evidence(best)], matched };
  }

  return (question: string) => {
    if (/\b(?:not|never|except|excluding|isn['’]t|didn['’]t)\b/i.test(question)) return;
    const q = normalise(question.replace(/['’]s\b/gi, ''));
    if (/^(?:who |(?:which|what) (?:\w+ ){0,3}(?:author|writer|novelist|poet|playwright)\b|name the author )/.test(q))
      return byWork(q);
    if (/\b(?:novel|novella|book|story|tale|work|memoir|epic|poem|play|thriller|collection|title|romance|adventure|fantasy|mystery)\b/.test(q))
      return byPlot(q, clues(question));
  };
}

export function bookCandidate(input: CheckInput, search: ReturnType<typeof bookSearch>) {
  const hit = search(input.question);
  if (!hit || !normalise(hit.expected) || normalise(input.answer) !== normalise(hit.expected)) return;
  if (contains(normalise(input.question), normalise(hit.expected))) return;
  const target = hit.expected;
  if (input.wrongOptions?.some((s) => matches(s, [{ label: target }], 'loose'))) return;
  return {
    id: input.id, question: input.question, answer: input.answer, wrongOptions: input.wrongOptions ?? [],
    kind: hit.kind, sources: hit.sources, matched: hit.matched,
  };
}
