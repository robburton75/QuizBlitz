/** Read-only Geography evidence. Resolve the full clue before seeing any answer. */
import fs from 'node:fs';
import { matches, normalise } from './text';
import type { CheckInput } from './types';

const factbook = 'https://github.com/factbook/factbook.json/blob/144d6977b2b01ac1cbd220de754c0a005616760b/';
const states = 'https://www.50states.com/nickname.htm';
const key = (s: string) => normalise(s).replace(/^the /, '').replace(/^st /, 'saint ');
const table = (name: string) => fs.readFileSync('scripts/factcheck/geography-' + name + '.tsv', 'utf8')
  .split(/\r?\n/).slice(1).filter(Boolean).map(line => line.split('\t'));

type Lead = { kind: string; subject: string; expected: string[]; nouns?: string[]; evidence: string; url: string };
type Index = Map<string, Lead | null>;

// Never break a tie with the bank answer, the options or the order of the source rows.
function add(index: Index, name: string, lead: Lead) {
  const k = key(name);
  if (!k || !lead.expected.length) return;
  const prev = index.get(k);
  if (prev === undefined) index.set(k, lead);
  else if (prev && key(prev.expected[0]) !== key(lead.expected[0])) index.set(k, null);
}

const aliases = new Map([
  ['United Kingdom', ['UK', 'U.K.']], ['United States', ['USA', 'US', 'U.S.', 'U.S.A.', 'United States of America']],
  ['Czechia', ['Czech Republic']], ['Burma', ['Myanmar']], ['DRC', ['Democratic Republic of the Congo']],
  ['Turkey', ['Türkiye']], ['Russian Federation', ['Russia']], ['Viet Nam', ['Vietnam']],
  ['Korea, Republic of', ['South Korea']], ['Iran, Islamic Republic of', ['Iran']],
  ['Tanzania, United Republic of', ['Tanzania']], ['Bolivia, Plurinational State of', ['Bolivia']],
]);
const names = (country: string) => [country, ...(aliases.get(country) ?? [])];
const parts = (s: string) => s.split(/[,;]| or /).map(x => x.replace(/\s*\([^)]*\)/g, '').trim())
  .filter(x => x && x !== 'NA' && !x.includes(' - '));

export function geographySearch(cities: string[][]) {
  const capital: Index = new Map(), byCapital: Index = new Map(), nationality: Index = new Map();
  const former: Index = new Map(), local: Index = new Map(), peak: Index = new Map(), domain: Index = new Map();
  const stateCapital: Index = new Map(), byStateCapital: Index = new Map(), nickname: Index = new Map();
  const countryOf: Index = new Map(), stateOf: Index = new Map(), rivers: Index = new Map();
  for (const [country, city, noun, adj, native, old, highest, code, path] of table('countries')) {
    const url = factbook + path;
    const lead = (kind: string, expected: string[], evidence: string) => ({ kind, subject: country, expected, evidence, url });
    const nouns = parts(noun.split(';')[0]);
    const demonyms = [...new Set([...nouns, ...parts(adj.split(';')[0])])];
    const summit = highest.match(/^([^0-9(;]+?) [\d,]+(?: m)?$/)?.[1];
    const simpleCapital = city && !/[();/]| and | or /.test(city);
    if (simpleCapital) add(byCapital, city, lead('Country from capital', names(country), city));
    for (const name of names(country)) {
      if (simpleCapital) add(capital, name, lead('Capital', [city], city));
      if (nouns.length) add(nationality, name, { ...lead('Nationality', demonyms, [noun, adj].filter(Boolean).join(' / ')), nouns });
      if (summit) add(peak, name, lead('Highest point', [summit], highest));
    }
    for (const name of native.split(/\/| or /).flatMap(parts))
      if (key(name) !== key(country)) add(local, name, lead('Local name', names(country), native));
    for (const name of parts(old)) add(former, name, lead('Former name', names(country), old));
    if (/^\.[a-z]{2}$/.test(code)) add(domain, code, lead('Internet code', names(country), code));
  }
  for (const [state, city, nick] of table('states')) {
    const base = { subject: state, evidence: city + ', ' + nick, url: states };
    add(stateCapital, state, { ...base, kind: 'State capital', expected: [city] });
    add(byStateCapital, city, { ...base, kind: 'State from capital', expected: [state] });
    const labels = nick === 'The Equality or Cowboy State' ? ['Equality State', 'Cowboy State'] : [nick];
    for (const label of labels) add(nickname, label, { ...base, kind: 'State nickname', expected: [state] });
  }
  for (const [city, country, region, id] of cities) {
    const base = { subject: city, evidence: [city, region, country].join(', '), url: 'https://www.geonames.org/' + id + '/' };
    add(countryOf, city, { ...base, kind: 'City to country', expected: names(country) });
    if (country === 'United States' && stateCapital.has(key(region)))
      add(stateOf, city, { ...base, kind: 'City to state', expected: [region] });
  }
  for (const [river, page, city] of table('rivers')) {
    add(rivers, city, { kind: 'River', subject: city, expected: [river, 'River ' + river, river + ' River'],
      evidence: river, url: 'https://en.wikipedia.org/wiki/' + page });
  }

  return (question: string): Lead | null | undefined => {
    const q = normalise(question).replace(/\bu s\b/g, 'us');
    let m;
    if ((m = q.match(/^(?:what is the name for a person from|what do you call (?:a person|someone) from|what is the demonym for) (.+)$/)))
      return nationality.get(key(m[1]));
    if ((m = q.match(/^(?:which|what) (?:us|american) state is (?:nicknamed|known as|called) (.+)$/)))
      return nickname.get(key(m[1]));
    if ((m = q.match(/^(?:what is|which city is|name) the (?:state )?capital (?:city )?of (.+)$/))) {
      const name = key(m[1]);
      if (/^(?:us )?state of /.test(name)) return stateCapital.get(name.replace(/^(?:us )?state of /, ''));
      if (q.includes(' the state capital ')) return stateCapital.get(name);
      if (capital.has(name) && stateCapital.has(name)) return;
      return capital.get(name) ?? stateCapital.get(name);
    }
    if ((m = q.match(/^(.+) is the capital (?:city )?of (?:which|what) (country|us state)$/)))
      return (m[2] === 'country' ? byCapital : byStateCapital).get(key(m[1]));
    if ((m = q.match(/^(?:which|what) country (?:was formerly|was once|used to be) (?:known as|called) (.+)$/)))
      return former.get(key(m[1]));
    if ((m = q.match(/^which country is (?:called|known as) (.+) (?:by its people|locally)$/)))
      return local.get(key(m[1]));
    if ((m = q.match(/^(?:what is|which is|name) the highest (?:mountain|peak|point) (?:in|of) (.+)$/)))
      return peak.get(key(m[1]));
    if ((m = q.match(/^(?:which|what) country (?:uses|has) the (?:internet|top level) (?:domain|domain name|code) ([a-z]{2})$/)))
      return domain.get(m[1]);
    if ((m = q.match(/^in (?:which|what) (country|us state) (?:is|would you find|can you find) (?:the city of )?(.+?)(?: located| situated)?$/)
      ?? q.match(/^(?:which|what) (country|us state) is (?:the city of )?(.+?) (?:in|located in|situated in)$/)))
      return (m[1] === 'country' ? countryOf : stateOf).get(key(m[2]));
    if ((m = q.match(/^(.+?) is (?:a city |located |situated )?in (?:which|what) (country|us state)$/)))
      return (m[2] === 'country' ? countryOf : stateOf).get(key(m[1]));
    const riverQuestion = normalise(question.replace(/,\s*(?:and\s+)?/gi, ' and '));
    if ((m = riverQuestion.match(/^(?:which|what) (?:major )?river (?:flows|runs|passes) through (.+)$/)
      ?? riverQuestion.match(/^(.+?) (?:lies|stands|is situated|is) on (?:the banks of )?(?:which|what) river$/))) {
      const places = m[1].split(' and ');
      const hits = places.map(place => rivers.get(key(place)));
      const first = hits[0];
      if (first && hits.every(hit => hit?.url === first.url))
        return { ...first, subject: hits.map(hit => hit!.subject).join(', ') };
    }
  };
}

// Additional templates only. Keep this report disjoint from the original preview.
export function geographyFollowUp() {
  const continents: Index = new Map();
  const capitals: Index = new Map();
  const url = 'https://unstats.un.org/unsd/methodology/m49/overview/';
  for (const [continent, countries] of table('continents')) {
    for (const country of countries.split('|')) {
      for (const name of names(country)) add(continents, name, {
        kind: 'Continent', subject: country, expected: [continent], evidence: country + ' in ' + continent, url,
      });
    }
  }
  for (const [country, city, , , , , , , path] of table('countries')) {
    // Accept Hanoi's alternate spelling explicitly. Leave administrative notes and split capitals alone.
    const expected = city === 'Hanoi (Ha Noi)' ? ['Hanoi', 'Ha Noi'] : [city];
    if (!city || /[();/]| and | or /.test(expected[0]) || ['Georgia', 'Indonesia', 'Israel'].includes(country)) continue;
    for (const name of names(country)) add(capitals, name, {
      kind: 'Capital', subject: country, expected, evidence: city, url: factbook + path,
    });
  }
  return (question: string) => {
    const q = normalise(question);
    const place = q.match(/^(?:on|in) (?:which|what) continent (?:is|does) (.+?)(?: lie| situated| located)?$/)
      ?? q.match(/^(?:which|what) continent is (.+?) (?:in|on|part of|located in|located on)$/)
      ?? q.match(/^(.+?) (?:is|lies) (?:in|on) (?:which|what) continent$/);
    if (place) return continents.get(key(place[1]));
    const capital = q.match(/^(?:state|give|identify|what s|whats) the capital (?:city )?of (.+)$/)
      ?? q.match(/^what city is the capital (?:city )?of (.+)$/);
    if (capital) return capitals.get(key(capital[1]));
  };
}

export function geographyCandidate(q: CheckInput, search: ReturnType<typeof geographySearch>) {
  if (q.timeSensitiveOverride) return;
  const hit = search(q.question);
  if (!hit) return;
  const options = q.wrongOptions ?? [];
  const labels = hit.expected.map(label => ({ label }));
  const answers = hit.kind === 'Nationality' ? q.answer.split(/\s*[()]\s*/).filter(Boolean) : [q.answer];
  if (hit.nouns && !hit.nouns.some(n => key(n) === key(answers[0] ?? ''))) return;
  if (!answers.length || !answers.every(a => hit.expected.some(label => key(label) === key(a)))) return;
  if (options.some(o => [o, ...o.split(/[()/,;]/)].some(a => matches(a, labels, 'strict', false) ||
      hit.expected.some(label => key(label) === key(a))))) return;
  return { id: q.id, topic: q.subCategory, question: q.question, answer: q.answer, wrongOptions: options, ...hit };
}
