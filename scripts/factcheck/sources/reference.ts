/** Small reference tables for stable, precisely worded questions. No network calls.
 * Derive the expected answer from the entire prompt before looking at the supplied answers.
 * Use exact comparison here: fuzzy matching can change a letter, a number or a state code.
 */
import { numericAnswer } from './local';
import type { CheckInput } from '../types';
import type { CheckOutcome } from '../engine';

const sources = {
  postal: ['US Postal Service', 'https://pe.usps.com/text/pub28/28apb.htm'],
  nato: ['NATO', 'https://www.nato.int/cps/en/natohq/declassified_136216.htm'],
  greek: ['Britannica', 'https://www.britannica.com/topic/Greek-alphabet'],
  planets: ['NASA', 'https://science.nasa.gov/solar-system/planets/'],
  moons: ['NASA JPL', 'https://ssd.jpl.nasa.gov/sats/elem/'],
  units: ['NIST', 'https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-4-two-classes-si-units-and-si-prefixes'],
  groups: ['PubChem', 'https://pubchem.ncbi.nlm.nih.gov/rest/pug/periodictable/JSON'],
  arithmetic: ['Integer calculation', undefined],
} as const;

const states = new Map(`AL Alabama|AK Alaska|AZ Arizona|AR Arkansas|CA California|CO Colorado|CT Connecticut|DE Delaware|FL Florida|GA Georgia|
HI Hawaii|ID Idaho|IL Illinois|IN Indiana|IA Iowa|KS Kansas|KY Kentucky|LA Louisiana|ME Maine|MD Maryland|MA Massachusetts|MI Michigan|
MN Minnesota|MS Mississippi|MO Missouri|MT Montana|NE Nebraska|NV Nevada|NH New Hampshire|NJ New Jersey|NM New Mexico|NY New York|
NC North Carolina|ND North Dakota|OH Ohio|OK Oklahoma|OR Oregon|PA Pennsylvania|RI Rhode Island|SC South Carolina|SD South Dakota|
TN Tennessee|TX Texas|UT Utah|VT Vermont|VA Virginia|WA Washington|WV West Virginia|WI Wisconsin|WY Wyoming`
  .split('|').map((s) => [s.trim().slice(0, 2), s.trim().slice(3)]));
const nato = 'Alfa Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliett Kilo Lima Mike November Oscar Papa Quebec Romeo Sierra Tango Uniform Victor Whiskey X-ray Yankee Zulu'.split(' ');
const ordinals = 'first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth twenty-first twenty-second twenty-third twenty-fourth'.split(' ');
const greek = 'Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota Kappa Lambda Mu Nu Xi Omicron Pi Rho Sigma Tau Upsilon Phi Chi Psi Omega'.split(' ');
const planets = 'Mercury Venus Earth Mars Jupiter Saturn Uranus Neptune'.split(' ');
const satellites = {
  Mars: 'Phobos Deimos',
  Jupiter: 'Io Europa Ganymede Callisto Amalthea Thebe Adrastea Metis',
  Saturn: 'Mimas Enceladus Tethys Dione Rhea Titan Hyperion Iapetus Phoebe',
  Uranus: 'Ariel Umbriel Titania Oberon Miranda Puck',
  Neptune: 'Triton Nereid Proteus Larissa',
};
const families = {
  'Noble gases': 'Helium Neon Argon Krypton Xenon Radon',
  'Alkali metals': 'Lithium Sodium Potassium Rubidium Caesium Cesium Francium',
  'Alkaline earth metals': 'Beryllium Magnesium Calcium Strontium Barium Radium',
  Halogens: 'Fluorine Chlorine Bromine Iodine Astatine',
};
const parent = (groups: Record<string, string>, name: string) =>
  Object.keys(groups).find((group) => groups[group].toLowerCase().split(' ').includes(name.toLowerCase()));

// Only the quantity -> unit direction. For example, a joule can measure both work and energy.
const units = new Map<string, string>([
  ['length', 'metre'], ['mass', 'kilogram'], ['time', 'second'], ['electric current', 'ampere'],
  ['thermodynamic temperature', 'kelvin'], ['amount of substance', 'mole'], ['luminous intensity', 'candela'],
  ['force', 'newton'], ['energy', 'joule'], ['power', 'watt'], ['electrical resistance', 'ohm'],
  ['electric potential difference (voltage)', 'volt'], ['electric charge', 'coulomb'], ['frequency', 'hertz'],
  ['pressure', 'pascal'], ['magnetic flux density', 'tesla'], ['magnetic flux', 'weber'],
  ['electrical capacitance', 'farad'], ['inductance', 'henry'], ['radioactivity', 'becquerel'],
  ['absorbed radiation dose', 'gray'],
]);

type Fact = { kind: keyof typeof sources; expected: string };
function resolve(q: string): Fact | null {
  const fact = (kind: Fact['kind'], expected: string | undefined) => expected ? { kind, expected } : null;
  let m = q.match(/^which (?:us|u\.s\.) state has the postal abbreviation ([a-z]{2})$/i);
  if (m) return fact('postal', states.get(m[1].toUpperCase()));
  m = q.match(/^what word represents the letter ([a-z]) in the nato phonetic alphabet$/i);
  if (m) return fact('nato', nato[m[1].toUpperCase().charCodeAt(0) - 65]);
  m = q.match(/^which letter does ['"]?([a-z-]+)['"]? represent in the nato phonetic alphabet$/i);
  if (m) return fact('nato', nato.find((word) => word.toLowerCase() === m![1].toLowerCase())?.[0]);
  m = q.match(/^what is the ([a-z-]+) letter of the greek alphabet$/i);
  if (m) return fact('greek', greek[ordinals.indexOf(m[1].toLowerCase())]);
  m = q.match(/^which planet is (?:the )?([a-z]+) from the sun$/i);
  if (m) return fact('planets', planets[ordinals.indexOf(m[1].toLowerCase())]);
  m = q.match(/^in order from the sun, what position is ([a-z]+)$/i);
  if (m) return fact('planets', ordinals[planets.findIndex((p) => p.toLowerCase() === m![1].toLowerCase())]);
  m = q.match(/^([a-z]+) is a moon of which planet$/i);
  if (m) return fact('moons', parent(satellites, m[1]));
  m = q.match(/^what is the si unit of (.+)$/i);
  if (m) return fact('units', units.get(m[1].toLowerCase()));
  m = q.match(/^to which group of the periodic table does ([a-z]+) belong: noble gases, alkali metals, alkaline earth metals or halogens$/i);
  if (m) return fact('groups', parent(families, m[1]));
  m = q.match(/^(?:what is|calculate|find) the (sum|product|difference) of (\d{1,7}) and (\d{1,7})$/i);
  if (m) {
    const [a, b] = [Number(m[2]), Number(m[3])];
    const op = m[1].toLowerCase();
    if (op === 'difference' && a < b) return null;
    return fact('arithmetic', String(op === 'sum' ? a + b : op === 'product' ? a * b : a - b));
  }
  m = q.match(/^what is (\d{1,4}) per ?cent of (\d{1,7})$/i);
  if (m) return fact('arithmetic', String(Number(m[1]) * Number(m[2]) / 100));
  return null;
}

const symbols = new Map<string, string>([
  ['metre', 'm'], ['kilogram', 'kg'], ['second', 's'], ['ampere', 'A'], ['kelvin', 'K'], ['mole', 'mol'],
  ['candela', 'cd'], ['newton', 'N'], ['joule', 'J'], ['watt', 'W'], ['ohm', 'Ω'], ['volt', 'V'],
  ['coulomb', 'C'], ['hertz', 'Hz'], ['pascal', 'Pa'], ['tesla', 'T'], ['weber', 'Wb'], ['farad', 'F'],
  ['henry', 'H'], ['becquerel', 'Bq'], ['gray', 'Gy'],
]);

export function checkReference(q: string, input: CheckInput): CheckOutcome | null {
  const match = resolve(q);
  if (!match) return null;
  const { kind, expected } = match;
  const [source, sourceUrl] = sources[kind];
  const base = { source, sourceUrl, sourceSays: expected, checker: 'reference:' + kind, timeSensitive: false };
  const exact = (s: string) => s.trim().toLowerCase() === expected.toLowerCase();
  if (!exact(input.answer)) return { ...base, status: 'Unconfirmed', answerVerified: false, detail: 'Check wording, spelling or units.' };

  // For conflicts err on the side of holding a question, including alternate spellings and symbols.
  const key = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, '');
  const alternatives = new Map([['alfa', 'alpha'], ['juliett', 'juliet'], ['whiskey', 'whisky'], ['metre', 'meter'], ['lambda', 'lamda'], ['ampere', 'amp']]);
  const conflicts = (input.wrongOptions ?? []).filter((option) => {
    if (kind === 'arithmetic') return numericAnswer(option) === Number(expected);
    const alt = key(option);
    return alt === key(expected) || alt === alternatives.get(key(expected)) ||
      (kind === 'units' && symbols.get(expected)?.toLowerCase() === option.trim().toLowerCase()) ||
      (kind === 'planets' && ordinals.includes(expected) && parseInt(option, 10) === ordinals.indexOf(expected) + 1);
  });
  if (conflicts.length) return { ...base, status: 'Disputed', answerVerified: true, conflictingOptions: conflicts, detail: 'Check for an equivalent option: ' + conflicts.join(', ') };
  return { ...base, status: 'Verified', answerVerified: true };
}
