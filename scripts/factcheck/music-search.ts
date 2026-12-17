/** Local recording and album credits. A chart appearance is only a lead for a reviewer. */
import { parseCsv } from '../db/lib/parsers';
import { matches, normalise } from './text';
import type { CheckInput } from './types';

type Chart = 'hot-100' | 'billboard-200';
type Credit = { chart: Chart; title: string; performer: string; week: string; rank: number };
type Index = Map<string, Credit[]>;

const artist = (s: string) => {
  const name = normalise(s);
  return /^(the who|the band|the the)$/.test(name) ? name : name.replace(/^the /, '');
};
const generic = /^(?:song|band|artist|group|singer|hit|album|record|single|music|love|who|what|when|where|which|with|from|this|that|various artists|soundtrack|original cast|unknown)$/;
const add = (index: Index, key: string, credit: Credit) => {
  if (!key || generic.test(key)) return;
  const group = index.get(key);
  if (group) group.push(credit);
  else index.set(key, [credit]);
};

// The two pinned files have no embedded newlines. Parse one CSV record at a time
// and keep one representative week per year, even when the file is out of order.
export function* chartCredits(chart: Chart, csv: string): Generator<Credit> {
  const best = new Map<string, Credit>();
  for (const line of csv.split(/\r?\n/)) {
    if (!line || line.startsWith('chart_week,')) continue;
    const [week, position, title, performer] = parseCsv(line, ',')[0].cells;
    const rank = Number(position);
    if (!/^\d{4}-\d\d-\d\d$/.test(week) || !Number.isInteger(rank) || rank < 1 ||
        rank > (chart === 'hot-100' ? 100 : 200) || !title || !performer ||
        title === 'NA' || performer === 'NA') continue;
    const k = [week.slice(0, 4), title, performer].join('\t');
    const old = best.get(k);
    if (!old || rank < old.rank || (rank === old.rank && week < old.week))
      best.set(k, { chart, title, performer, week, rank });
  }
  yield* best.values();
}

// Compare complete phrases. A single word needs quotation marks or a year
// and title case, so everyday words in the clue do not become artist names.
function phrases(index: Index, text: string, year?: string) {
  const words = normalise(text).split(' ');
  const marked = new Set(Array.from(text.matchAll(/(?:^|\s)["“‘'](.+?)["”’'](?=[.,?!\s]|$)/g), (m) => normalise(m[1])));
  if (year) for (const word of text.match(/\b[A-Z][\w-]{3,}\b/g) ?? []) marked.add(normalise(word));
  const found = new Set<Credit>();
  for (let i = 0; i < words.length; i++) {
    for (let end = Math.min(i + 18, words.length); end > i; end--) {
      const phrase = words.slice(i, end).join(' ');
      const group = index.get(phrase);
      if (!group || (end === i + 1 && !marked.has(phrase))) continue;
      for (const credit of group) if (!year || credit.week.startsWith(year)) found.add(credit);
      i = end - 1;
      break;
    }
  }
  return [...found];
}

export function musicSearch(credits: Iterable<Credit>) {
  const titles: Index = new Map(), artists: Index = new Map();
  for (const c of credits) {
    const performer = artist(c.performer);
    if (!performer || generic.test(performer) || !normalise(c.title)) continue;
    add(titles, normalise(c.title), c);
    add(artists, performer, c);
  }
  return (text: string) => {
    const q = normalise(text);
    if (/\b(?:not|except|excluding|didnt|wasnt|isnt|chart|charts|number one|no 1|uk|british charts|billboard|wrote|written|composer|composed|produced|lyrics|followed|preceded|next|first|last|originally)\b/.test(q)) return;
    const years = q.match(/\b(?:19|20)\d{2}\b/g) ?? [];
    if (years.length > 1) return;
    // A later noun (for example "which song has the singer ...") can describe the clue.
    const subject = q.match(/^(?:which|what) (?:\w+ ){0,5}?(artists?|singers?|bands?|group|duo|act|rapper|performer|musician|rocker|star|vocalist|pianist|guitarist|trio|sang|recorded|song|hit|album|track|single|ballad)\b/);
    const askArtist = q.startsWith('who ') || (!!subject && !/^(song|hit|album|track|single|ballad)$/.test(subject[1]));
    const askTitle = /\b(?:song|tune|single|hit|ballad|album|lp|record|track|anthem|duet|disco classic)\b/.test(q);
    if (!askArtist && !askTitle) return;
    const album = /\b(?:album|lp)\b/.test(q);
    const song = /\b(?:song|single|hit|ballad|track|anthem|duet|tune|sang|sings|sung)\b/.test(q);
    if (album && song) return;
    const clue = askArtist ? text : text.replace(/['’]s\b/gi, '');
    let candidates = phrases(askArtist ? titles : artists, clue, years[0])
      .filter((c) => album ? c.chart === 'billboard-200' : !song || c.chart === 'hot-100');
    // "Never" can occur inside a title. Exclude it everywhere else.
    if (/\bnever\b/.test(q)) {
      if (!askArtist) return;
      candidates = candidates.filter((c) => !/\bnever\b/.test(q.replace(normalise(c.title), '')));
    }
    if (!candidates.length) return;
    return { askArtist, candidates };
  };
}

function creditsFor(c: Credit, text: string) {
  const names = [c.performer];
  // Only separate a collaborator or backing band if the question names them explicitly.
  const pair = c.performer.match(/^(.+?) (?:Featuring|Feat\.?|With|&) (.+)$/i);
  if (pair && (' ' + normalise(text) + ' ').includes(' ' + normalise(pair[2]) + ' ')) names.push(pair[1]);
  return names;
}

export function musicCandidate(input: CheckInput, search: ReturnType<typeof musicSearch>) {
  const hit = search(input.question);
  if (!hit) return;
  const { askArtist, candidates } = hit;
  const compare = askArtist ? artist : normalise;
  const answer = compare(input.answer);
  if (!answer || (' ' + normalise(input.question) + ' ').includes(' ' + answer + ' ')) return;
  const labels = (c: Credit) => askArtist ? creditsFor(c, input.question) : [c.title];
  const options = input.wrongOptions ?? [];
  if (options.some((s) => matches(s, [{ label: input.answer }], 'strict') ||
      candidates.some((c) => labels(c).some((a) => compare(s) === compare(a))))) return;
  const paired = candidates.filter((c) => labels(c).some((name) => compare(name) === answer));
  if (!paired.length) return;
  const sources = new Map<string, Credit>();
  for (const c of paired) {
    const k = [c.chart, normalise(c.title), artist(c.performer)].join('\t');
    const old = sources.get(k);
    if (!old || c.week < old.week) sources.set(k, c);
  }
  return {
    id: input.id, question: input.question, answer: input.answer, wrongOptions: options,
    kind: askArtist ? 'Artist' : 'Title',
    otherCredits: candidates.some((c) => !paired.includes(c)),
    sources: [...sources.values()].map((c) => ({
      ...c, url: 'https://www.billboard.com/charts/' + c.chart + '/' + c.week + '/',
    })),
  };
}
