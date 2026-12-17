/** Evidence for review only. A TV credit does not prove every detail of a question. */
import type { CheckInput } from './types';
import { matches, normalise } from './text';

export type Show = {
  id: number; name: string; url: string; premiered: string; ended: string | null;
  summary: string; lastEpisode?: string;
};
export type Credit = { person: string; role: string; type: 'Cast' | 'Creator' };

const clean = (s: string) => normalise(s.replace(/['’]s\b/gi, ''));
const title = (s: string) => normalise(s).replace(/^the /, '');
const contains = (text: string, phrase: string) => !!phrase && (' ' + text + ' ').includes(' ' + phrase + ' ');
const filler = new Set((
  'which what when where whose with from this that their they about and for the into his her was were are ' +
  'also its has who made did have does first last drama comedy sitcom soap show series shows television ' +
  'programme starred stars starring played plays character characters actor actress features featuring ' +
  'follows named called episode season set based title aired american british popular long running'
).split(' '));
const terms = (s: string) => new Set(clean(s).split(' ').filter((w) => /^[a-z]{3,}$/.test(w) && !filler.has(w)));

function onAir(s: Show, q: string) {
  const date = q.match(/\b(?:19|20)\d\d\b/g) ?? [];
  if (!date.length) return true;
  if (date.length > 1) return false;
  const year = date[0]!;
  if (/\b(?:ended|finished|finale|cancelled)\b/.test(q)) return s.ended?.startsWith(year);
  if (/\b(?:premiered|debuted|began|launched)\b/.test(q)) return s.premiered.startsWith(year);
  return s.premiered.slice(0, 4) <= year && (!s.ended || s.ended.slice(0, 4) >= year);
}

function add<T>(map: Map<string, T[]>, key: string, value: T) {
  const list = map.get(key);
  if (list) list.push(value);
  else map.set(key, [value]);
}

// Rank summaries from clue words alone. An isolated rare word or a close tie is insufficient.
export function tvSearch(shows: Show[]) {
  const titles = new Map<string, Show[]>(), plots = new Map<string, Show[]>();
  for (const s of shows) {
    add(titles, title(s.name), s);
    for (const word of terms(s.summary)) add(plots, word, s);
  }

  function byPlot(question: string) {
    const words = terms(question);
    const scores = new Map<Show, number>();
    for (const word of words) {
      const group = plots.get(word);
      if (!group || group.length > shows.length / 8) continue;
      const weight = Math.log(shows.length / group.length);
      for (const s of group) scores.set(s, (scores.get(s) ?? 0) + weight);
    }
    let top = 0, second = 0, best: Show | undefined;
    for (const [show, score] of scores) {
      if (score > top) { second = top; top = score; best = show; }
      else second = Math.max(second, score);
    }
    if (!best || top < 14 || second >= top * 0.75) return;
    const plot = terms(best.summary);
    const matched = [...words].filter((w) => plot.has(w));
    if (matched.length >= 2) return { show: best, matched };
  }

  return (input: CheckInput) => {
    const q = clean(input.question);
    if (/\b(?:not|never|except|excluding|isnt|wasnt|werent|doesnt|didnt|without)\b/.test(q)) return;
    const answer = title(input.answer);
    if (!answer || contains(q, answer) || input.wrongOptions?.some((x) =>
      title(x) === answer || matches(x, [{ label: input.answer }], 'strict'))) return;
    const asksPerson = /^(?:who|which (?:actor|actress|star|performer|novelist|writer|producer|creator))\b/.test(q);
    const kind = asksPerson ? (/\b(?:created|creator)\b/.test(q) ? 'Creator' : 'Actor') : 'Title';
    const choices = new Set<Show>();
    if (kind === 'Title') {
      if (!/\b(?:show|series|sitcom|soap|comedy|drama|cartoon|thriller|programme|program|contest|western|miniseries|tv|television)\b/.test(q)) return;
      for (const value of [input.answer, ...(input.wrongOptions ?? [])])
        for (const s of titles.get(title(value)) ?? []) if (onAir(s, q)) choices.add(s);
      if (![...choices].some((s) => title(s.name) === answer)) return;
    } else {
      // A person needs a named programme. Prefer the longest complete title at a given position.
      if (kind === 'Actor' && !/\b(?:plays?|played|portrays?|portrayed|voiced)\b/.test(q)) return;
      const clue = kind === 'Creator' ? input.question.split(/\b(?:created|creator of)\s+/i).pop()! : input.question;
      const words = normalise(clue).split(' ');
      const capitals = new Set(input.question.match(/\b[A-Z][\w'-]+/g)?.map(normalise));
      for (let i = 0; i < words.length; i++) {
        for (let end = Math.min(words.length, i + 14); end > i; end--) {
          const name = words.slice(i, end).join(' ').replace(/^the /, '');
          if (!name.includes(' ') && (name.length < 5 || filler.has(name) ||
              !capitals.has(name))) continue;
          const list = titles.get(name);
          if (!list) continue;
          for (const s of list) if (onAir(s, q)) choices.add(s);
          i = end - 1;
          break;
        }
      }
      if (new Set([...choices].map((s) => title(s.name))).size !== 1) return;
    }
    if (!choices.size || choices.size > 6) return;
    const plot = kind === 'Title' ? byPlot(input.question) : undefined;
    return { input, kind, choices: [...choices], q, plot } as const;
  };
}

type Plan = NonNullable<ReturnType<ReturnType<typeof tvSearch>>>;

// A programme shared by many questions gets one lookup. Break ties deterministically.
export function creditQueue(plans: Plan[]) {
  const counts = new Map<number, number>();
  for (const plan of plans) {
    if (plan.kind === 'Title' && !/\b[A-Z][\w'.’-]*\s+[A-Z][\w'.’-]+/.test(plan.input.question)) continue;
    for (const s of plan.choices) counts.set(s.id, (counts.get(s.id) ?? 0) + 1);
  }
  return [...counts.keys()].sort((a, b) => counts.get(b)! - counts.get(a)! || a - b);
}

// Rebuild the original ranking even when some approved questions have left Unsupported.
// Only previously unseen questions involving a deferred programme can gain evidence.
export function tvBatch(current: CheckInput[], search: ReturnType<typeof tvSearch>, previous?: CheckInput[]) {
  const cap = 600;
  const seen = new Set(previous?.map((q) => q.id));
  const fresh = current.filter((q) => !seen.has(q.id));
  const plans = fresh.map(search).filter((p) => p !== undefined);
  const original = (previous ?? []).map(search).filter((p) => p !== undefined);
  const queue = creditQueue([...plans, ...original]);
  const first = queue.slice(0, cap);
  const rest = queue.slice(cap);
  if (!previous) return { plans, ids: first, priorIds: [], deferred: rest.length };
  if (fresh.length !== 1280 || original.length !== 715 || queue.length !== 917)
    throw new Error('Cannot reconstruct the original TV scan. Expected 1280 other questions, 715 prior matches and 917 programmes. Found ' +
      [fresh.length, original.length, queue.length].join(', ') + '. No new credit requests or report.');
  const pending = new Set(rest);
  return {
    plans: plans.filter((p) => p.choices.some((s) => pending.has(s.id))),
    ids: rest, priorIds: first, deferred: 0,
  };
}

export function tvCandidate(plan: Plan, credits: Map<number, Credit[]>) {
  const { q, input, choices, kind, plot } = plan;
  // A lookup cap must not turn an unexamined alternative into a unique match.
  if (choices.some((s) => credits.has(s.id)) && choices.some((s) => !credits.has(s.id))) return;
  const evidence = choices.flatMap((s) => {
    const cast = credits.get(s.id) ?? [];
    const people = new Set<string>(), roles = new Set<string>();
    const found = cast.filter((c) => {
      const person = normalise(c.person), role = clean(c.role).replace(/^(?:dr|mr|ms|mrs) /, '');
      const named = person.includes(' ') && contains(q, person);
      const part = c.type === 'Cast' && role.includes(' ') && contains(q, role);
      if (kind === 'Creator') return c.type === 'Creator';
      if (kind === 'Actor') return part;
      if (/\b(?:co create|co created|created|creator)\b/.test(q)) return named && c.type === 'Creator';
      if (named && c.type === 'Cast') people.add(person);
      if (part) roles.add(person);
      return c.type === 'Cast' && (named || part);
    });
    if (people.size && roles.size && ![...people].some((p) => roles.has(p))) return [];
    const episode = s.ended && s.lastEpisode && terms(s.lastEpisode).size >= 2 && contains(q, clean(s.lastEpisode)) ? s.lastEpisode : undefined;
    const matched = plot?.show.id === s.id ? plot.matched : [];
    if (!found.length && !(kind === 'Title' && (episode || matched.length))) return [];
    return [{ s, found, matched, episode }];
  });
  // Refuse ambiguous remakes, rival options and roles credited to several people.
  if (evidence.length !== 1) return;
  const { s, found, matched, episode } = evidence[0];
  if (kind === 'Title') {
    if (title(s.name) !== title(input.answer)) return;
  } else {
    if (new Set(found.map((c) => normalise(c.person))).size !== 1 ||
        normalise(found[0].person) !== normalise(input.answer) ||
        input.wrongOptions?.some((x) => matches(x, [{ label: input.answer }], 'loose'))) return;
  }
  return {
    id: input.id, question: input.question, answer: input.answer, wrongOptions: input.wrongOptions ?? [],
    kind, show: s.name, premiered: s.premiered, ended: s.ended, url: s.url,
    credits: found, episode, matched, summary: matched.length ? s.summary : undefined,
  };
}
