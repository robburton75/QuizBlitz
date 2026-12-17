/** One-based positions refer only to this exact export. No question bank IDs in source control. */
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

export function geographyHolds() {
  if (fingerprint([...holds.keys()]) !== '91898dfdd828f4d6cb10632c5db4b9ab5e638a2c5db2e401488256f14ae8ec99')
    throw new Error('The Geography exclusions have changed. Recheck the recommendations.');
  return new Map(holds);
}

export function reviewedGeography(text: string) {
  const rows = JSON.parse(text.replace(/^\uFEFF/, ''))?.rows;
  if (!Array.isArray(rows) || rows.length !== 227 ||
      fingerprint(rows) !== 'd21c96e9d6a36dcdc2ed232ccd189827bc1e6af2f2f9b83df3010895159f7e30')
    throw new Error('Expected the original 227 ordered candidates in geography-review.json. Keep the original export.');
  const excluded = geographyHolds();
  return (rows as GeographyRow[]).map((row, i) => ({
    ...row,
    recommendation: excluded.has(i + 1) ? 'Hold' : 'Approve',
    reason: excluded.get(i + 1),
    contextUrl: context.get(i + 1),
  }));
}
