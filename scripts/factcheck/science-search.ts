/** Resolve clues independently of stored answers. All results are review leads only. */
import fs from 'node:fs';
import { normalise } from './text';
import type { CheckInput } from './types';

type Lead = {
  kind: string; expected: string[]; evidence: string; url: string;
  matched?: string[]; missing?: string[]; sense?: string;
};
const sources: Record<string, string> = {
  Element: 'https://pubchem.ncbi.nlm.nih.gov/rest/pug/periodictable/JSON',
  Unit: 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-4-two-classes-si-units-and-si-prefixes',
  Medical: 'https://medlineplus.gov/appendixb.html',
  Root: 'https://medlineplus.gov/appendixa.html',
  Star: 'https://en.wikipedia.org/wiki/IAU_designated_constellations',
  First: 'https://en.wikipedia.org/wiki/List_of_spaceflight_records',
};
const clean = (s: string) => s.trim().replace(/[?.]$/, '').replace(/[‘’“”"']/g, '').replace(/\s+/g, ' ');
const key = (s: string) => clean(s).toLowerCase().replace(/^(?:the|a|an) /, '');
const formula = (s: string) => s.trim().replace(/[₀-₉]/g, c => String(c.charCodeAt(0) - 0x2080));

function references() {
  const facts = new Map<string, Lead | null>();
  const symbols = new Map<string, Lead>();
  const data = fs.readFileSync('scripts/factcheck/science-facts.tsv', 'utf8');
  for (const line of data.trimEnd().split(/\r?\n/).slice(1)) {
    const [kind, subject, values, ref] = line.split('\t');
    const names = subject.split('|'), answers = values.split('|');
    const url = kind === 'Planet' ? 'https://science.nasa.gov/' + ref + '/facts/'
      : kind === 'Formula' ? 'https://pubchem.ncbi.nlm.nih.gov/compound/' + ref : sources[kind];
    if (!url) throw new Error('Unknown Science reference: ' + kind);
    const evidence = names.join(' / ') + ' — ' + answers.join(' / ') + (kind === 'Element' ? ', atomic number ' + ref : '');
    function add(patterns: string[], expected: string[], label = kind) {
      for (const pattern of patterns) {
        const k = key(pattern);
        facts.set(k, facts.has(k) ? null : { kind: label, expected, evidence, url });
      }
    }
    if (kind === 'Element') {
      symbols.set(values, { kind, expected: names, evidence, url });
      add(['which element has atomic number ' + ref, 'what element has the atomic number ' + ref,
        'which element has the atomic number ' + ref, 'which element has ' + ref + ' protons',
        'what element has atomic number ' + ref], names);
    }
    for (const name of names) {
      if (kind === 'Element') {
        add(['what is the atomic number of ' + name, 'how many protons does ' + name + ' have',
          'how many protons are in an atom of ' + name], [ref], 'Atomic number');
        add(['what is the chemical symbol for ' + name, 'what is the symbol for ' + name,
          'give the chemical symbol for ' + name, 'what is the chemical symbol of ' + name], answers, 'Symbol');
      } else if (kind === 'Formula') {
        add(['what is the chemical formula for ' + name, 'what is the chemical formula of ' + name,
          'what is the molecular formula of ' + name, 'what is the formula for ' + name], answers);
      } else if (kind === 'Unit') {
        add(['the ' + name + ' is the si unit of what quantity', 'what does a ' + name + ' measure',
          'what is measured in ' + name + 's', 'a ' + name + ' is a unit of what'], answers, 'Quantity');
      } else if (kind === 'Star') {
        add(['what is the brightest star in the constellation ' + name, 'what is the brightest star in ' + name], answers);
      } else if (kind === 'Planet') {
        if (['closest', 'nearest'].includes(name)) {
          add(['which planet is ' + name + ' to the Sun', 'what is the ' + name + ' planet to the Sun'], answers);
        } else if (!name.includes(' ')) {
          for (const scope of ['our solar system', 'the solar system']) {
            add(['what is the ' + name + ' planet in ' + scope, 'which is the ' + name + ' planet in ' + scope,
              'which planet is the ' + name + ' in ' + scope], answers);
          }
        } else add(['which planet ' + name, 'what planet ' + name], answers);
      } else if (kind === 'First') {
        add(['who was the first ' + name, 'who became the first ' + name], answers);
      } else if (kind === 'Medical') {
        add(['what does ' + name + ' stand for', 'in medicine, what does ' + name + ' stand for',
          'what does the medical abbreviation ' + name + ' stand for'], answers);
      } else if (kind === 'Root') {
        for (const word of [name, name + '-']) {
          add(['what does the medical prefix ' + word + ' mean', 'what does the prefix ' + word + ' mean',
            'in medical terminology, what does ' + word + ' mean'], answers);
        }
      }
    }
    for (const value of answers) {
      if (kind === 'Unit') add(['what is the si unit for ' + value, 'what is the si unit of ' + value,
        'what is the unit of ' + value, 'what is the si unit used to measure ' + value], names);
      if (kind === 'Star') add(['in which constellation is ' + value, 'in which constellation is the star ' + value,
        'which constellation contains ' + value], names, 'Constellation');
    }
  }
  return (question: string) => {
    const clue = clean(question);
    const symbol = clue.match(/^(?:which|what) (?:chemical )?element (?:has (?:the )?(?:chemical )?symbol|is represented by (?:the symbol )?) *([A-Za-z]{1,2})$/i)
      ?? clue.match(/^([A-Za-z]{1,2}) is the (?:chemical )?symbol for (?:which|what) element$/i);
    return symbol ? symbols.get(symbol[1]) : facts.get(key(clue));
  };
}

// Additional whole-clue templates only. Reuse the same case-sensitive symbol lookup.
export function scienceFollowUp() {
  const lookup = references();
  return (question: string): Lead | undefined => {
    const clue = clean(question);
    const symbol = clue.match(/^(?:identify|name) the (?:chemical )?element (?:represented by (?:(?:the )?(?:chemical )?symbol )?|with (?:the )?(?:chemical )?symbol )([a-z]{1,2})$/i)
      ?? clue.match(/^([a-z]{1,2}) (?:represents|is the (?:chemical )?symbol of) (?:which|what) element$/i);
    if (symbol) return lookup(symbol[1] + ' is the symbol for which element') ?? undefined;
    const number = clue.match(/^(?:identify|name) the (?:chemical )?element with (?:the )?atomic number ([1-9]\d{0,2})$/i);
    if (number) return lookup('which element has atomic number ' + number[1]) ?? undefined;
    const element = clue.match(/^(?:state|identify|name) the (?:chemical )?symbol (?:for|of) ([a-z]+)$/i);
    if (element) return lookup('what is the symbol for ' + element[1]) ?? undefined;
    const atom = clue.match(/^(?:state|give|identify) the atomic number of ([a-z]+)$/i);
    if (atom) return lookup('what is the atomic number of ' + atom[1]) ?? undefined;
  };
}

// The second scan found a different word order in the remaining Elements pool.
export function sciencePilotSymbols() {
  const lookup = references();
  return (question: string): Lead | undefined => {
    const symbol = clean(question).match(/^(?:the )?(?:chemical )?symbol ([a-z]{1,2}) (?:stands for|represents|is for) (?:which|what) (?:chemical )?element$/i);
    if (symbol) return lookup(symbol[1] + ' is the symbol for which element') ?? undefined;
  };
}

// Take the midpoint of each interval in question ID order, without using the answers.
export function scienceSample<T>(examples: T[], limit: number) {
  const n = Math.min(limit, examples.length);
  return Array.from({ length: n }, (_, i) => examples[Math.floor((i + 0.5) * examples.length / n)]);
}

export interface Definition { sense: string; labels: string[]; gloss: string }

// WordNet data.noun stores a hexadecimal word count followed by word / lexical ID pairs.
export function parseNouns(text: string): Definition[] {
  const nouns: Definition[] = [];
  for (const row of text.split(/\r?\n/)) {
    if (!/^\d{8} \d\d n /.test(row)) continue;
    const [head, gloss] = row.split(' | ');
    const fields = head.split(' ');
    const count = parseInt(fields[3], 16);
    const labels = Array.from({ length: count }, (_, i) => fields[4 + i * 2].replace(/_/g, ' '));
    nouns.push({ sense: fields[0], labels, gloss: gloss.split(/; "/)[0].trim() });
  }
  return nouns;
}

const stop = new Set(('the that this with from which what who where when how why are was were does did for and also one ' +
  'its into their them has have had his her they these those can you name term word called call known given used ' +
  'type kind often usually commonly another would scientific medical science refers').split(' '));
function terms(s: string) {
  return new Set(normalise(s).split(' ').filter(w => w.length >= 3 && !stop.has(w))
    .map(w => w.length > 4 ? w.replace(/([^su])s$/, '$1') : w));
}

export function scienceSearch(nouns: Definition[]) {
  const lookup = references();
  const index = new Map<string, number[]>();
  const synonyms = new Map<string, Definition | null>();
  nouns.forEach((n, i) => {
    for (const label of n.labels) {
      const k = key(label);
      if (synonyms.get(k) !== n) synonyms.set(k, synonyms.has(k) ? null : n);
    }
    for (const term of terms(n.gloss)) {
      const ids = index.get(term);
      if (ids) ids.push(i);
      else index.set(term, [i]);
    }
  });
  return (question: string): Lead | undefined => {
    const direct = lookup(question);
    if (direct !== undefined) return direct ?? undefined;
    // Do not use a dictionary to infer a number, a chemical expression or a negated claim.
    if (/\d|[₀-₉=+]|\b(?:formula|symbol|atomic number|si unit|stands? for|except|not|never|excluding|false|incorrect|least|first|last|most|only|either|or)\b|n['’]t\b/i.test(question)) return;
    const otherName = clean(question).match(/^what is (?:another name|the (?:common|medical|anatomical|scientific) (?:name|term)) for (.+)$/i)
      ?? clean(question).match(/^what is (.+?) (?:commonly|also|better) known as$/i);
    if (otherName) {
      const entry = synonyms.get(key(otherName[1]));
      if (!entry || entry.labels.length < 2) return;
      return { kind: 'Definition', sense: entry.sense, expected: entry.labels, evidence: entry.gloss,
        matched: [otherName[1]], missing: [], url: 'https://wordnet.princeton.edu/' };
    }
    const clues = [...terms(question)];
    if (clues.length < 2) return;
    const scores = new Map<number, number>();
    for (const term of clues) {
      const list = index.get(term);
      if (!list) continue;
      const weight = Math.log((nouns.length + 1) / list.length);
      for (const i of list) scores.set(i, (scores.get(i) ?? 0) + weight);
    }
    let winner = -1, top = 0, second = 0;
    for (const [i, score] of scores) {
      if (score > top) { second = top; winner = i; top = score; }
      else if (score > second) second = score;
    }
    if (winner < 0 || second >= top * 0.85) return;
    const { labels, sense, gloss } = nouns[winner];
    const words = terms(gloss);
    const matched = clues.filter(c => words.has(c));
    if (matched.length < 2 || matched.length < clues.length * 0.5) return;
    return { kind: 'Definition', expected: labels, sense, evidence: gloss, matched,
      missing: clues.filter(c => !words.has(c)), url: 'https://wordnet.princeton.edu/' };
  };
}

export function scienceCandidate(q: CheckInput, search: ReturnType<typeof scienceSearch>) {
  if (q.timeSensitiveOverride) return;
  const hit = search(q.question);
  if (!hit) return;
  const exact = ['Symbol', 'Formula', 'Atomic number'].includes(hit.kind);
  const compare = exact ? formula : key;
  const labels = new Set(hit.expected.map(compare));
  if (!labels.has(compare(q.answer))) return;
  const wrongOptions = q.wrongOptions ?? [];
  const alternatives = new Set(hit.expected.map(a => normalise(key(a))));
  if (wrongOptions.some(o => [o, ...o.split(/[();/]/)].some(s =>
    labels.has(compare(s)) || (!exact && alternatives.has(normalise(key(s))))))) return;
  if (hit.kind === 'Definition') {
    const answer = normalise(key(q.answer));
    if (answer.length < 3 || (' ' + normalise(q.question) + ' ').includes(' ' + answer + ' ')) return;
  }
  return { id: q.id, topic: q.subCategory, question: q.question, answer: q.answer, wrongOptions, ...hit };
}
