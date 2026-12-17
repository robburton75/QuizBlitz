/** One-based positions refer only to the corresponding fingerprinted export. No question bank IDs in source control. */
import { createHash } from 'node:crypto';

interface GeographyRow {
  id: number;
  topic: string;
  question: string;
  answer: string;
  wrongOptions: string[];
  kind: string;
  url: string;
}

const fingerprint = (value: unknown) => createHash('sha256').update(JSON.stringify(value)).digest('hex');

const holds = new Map<number, string>([
  [56, "Use Dane on its own. Danish is the adjective here."],
  [58, "Use Finn on its own. Finnish is the adjective here."],
  [67, "Use Pole on its own. Polish is the adjective here."],
  [69, "Use Spaniard on its own. Spanish is the adjective here."],
  [71, "Use Swede on its own. Swedish is the adjective here."],
  [74, "Use Turk on its own. Turkish is the adjective here."],
  [134, "The reference gives both Bosnian and Herzegovinian. Narrow the place in the clue or allow both responses."],
  [174, "Lisbon is on the northern shore of the Tagus estuary. Ask which river forms the estuary beside Lisbon."],
  [185, "The Tyne separates Newcastle and Gateshead. Ask which river the Millennium Bridge crosses between them."],
  [186, "Liverpool lies on the eastern side of the Mersey estuary. Ask which estuary it overlooks."],
  [188, "The Mekong runs along the international border beside Vientiane. Ask which river both capitals stand on."],
  [190, "Montreal is on an island and Quebec City stands on the bank. Ask which major river links the two cities."],
  [191, "Rotterdam lies on the Nieuwe Maas in the Rhine-Meuse delta. Ask about the river system or use Basel and Cologne."],
  [194, "Both the Ouse and Foss flow through York. Specify the river joined by the Foss in York."],
  [195, "Several rivers cross Turin, including the Po and Dora Riparia. Add the clue that it is Italy's longest river."],
  [223, "The Gilbert Islands are one group within modern Kiribati. Ask which country also includes the Phoenix Islands and part of the Line Islands."],
  [225, "Formosa is the historical name of the main island. Ask which island was historically called Formosa."],
]);

const context = new Map<number, string>([
  [174, "https://en.wikipedia.org/wiki/Lisbon"],
  [185, "https://en.wikipedia.org/wiki/Newcastle_upon_Tyne"],
  [186, "https://en.wikipedia.org/wiki/Liverpool"],
  [188, "https://en.wikipedia.org/wiki/Vientiane"],
  [190, "https://en.wikipedia.org/wiki/Montreal"],
  [191, "https://en.wikipedia.org/wiki/Rotterdam"],
  [194, "https://en.wikipedia.org/wiki/York"],
  [195, "https://en.wikipedia.org/wiki/Turin"],
  [223, "https://en.wikipedia.org/wiki/Kiribati"],
  [225, "https://en.wikipedia.org/wiki/Taiwan"],
]);

const followUpHolds = new Map<number, string>([
  [11, 'Amsterdam is correct. Add the missing article in “the Netherlands” before publishing.'],
  [13, 'Bern is the de facto capital. Ask which city serves as Switzerland’s federal city to avoid implying an official capital.'],
  [27, 'Manila is correct. Add the missing article in “the Philippines” before publishing.'],
  [52, 'The prompt gives away Singapore. Ask which Southeast Asian city-state has a capital of the same name and features Marina Bay.'],
  [99, 'The country name gives away Africa. Ask which landlocked country has Bangui as its capital instead.'],
  [183, 'The country name contains the answer Africa. Ask which country has Pretoria as its administrative capital instead.'],
]);

const first = {
  file: 'geography-review.json', count: 227, holds, context,
  rowsHash: 'd21c96e9d6a36dcdc2ed232ccd189827bc1e6af2f2f9b83df3010895159f7e30',
  holdsHash: '91898dfdd828f4d6cb10632c5db4b9ab5e638a2c5db2e401488256f14ae8ec99',
};
const second = {
  file: 'geography-follow-up.json', count: 207, holds: followUpHolds,
  context: new Map([[13, 'https://www.aboutswitzerland.eda.admin.ch/en/political-system']]),
  rowsHash: 'b6c9d15a10cd4306c3e011f74a621a01e83c0d156eac70ed040285b89960fcea',
  holdsHash: 'a80590fdbf971f27f09592faadba218516e4a1685c09bd2ef0d200771da9f2cb',
};

export function geographyHolds(followUp = false) {
  const batch = followUp ? second : first;
  if (fingerprint([...batch.holds.keys()]) !== batch.holdsHash)
    throw new Error('The Geography exclusions have changed. Recheck the recommendations.');
  return new Map(batch.holds);
}

export function reviewedGeography(text: string, followUp = false) {
  const batch = followUp ? second : first;
  const rows = JSON.parse(text.replace(/^\uFEFF/, ''))?.rows;
  if (!Array.isArray(rows) || rows.length !== batch.count || fingerprint(rows) !== batch.rowsHash)
    throw new Error(`Expected the original ${batch.count} ordered candidates in ${batch.file}. Keep the original export.`);
  const excluded = geographyHolds(followUp);
  return (rows as GeographyRow[]).map((row, i) => ({
    ...row,
    recommendation: excluded.has(i + 1) ? 'Hold' : 'Approve',
    reason: excluded.get(i + 1),
    contextUrl: batch.context.get(i + 1),
  }));
}
