import { createHash } from 'node:crypto';
import fs from 'node:fs';

type Item = { id: number; topic: string; question: string; answer: string; wrongOptions: string[] };
const hash = (text: string) => createHash('sha256').update(text).digest('hex');

// Position numbers are meaningful only within the exact ordered pilot sample.
export function pilotDecisions() {
  const text = fs.readFileSync('scripts/factcheck/science-pilot.tsv', 'utf8')
    .trim().replace(/\r\n/g, '\n').split('\n').slice(1);
  if (text.length !== 150 || hash(text.join('\n')) !== '567f6b9587277848aee6ebc01166c3b870b1787026b3ab79355e31d25cb46f88')
    throw new Error('Science pilot decisions have changed. Restore the reviewed file.');
  return text.map((line, i) => {
    const [position, recommendation, detail] = line.split('\t');
    if (+position !== i + 1 || !detail || !['Hold', 'Approve'].includes(recommendation))
      throw new Error('Invalid Science decision at position ' + (i + 1));
    return recommendation === 'Approve'
      ? { recommendation, links: detail.split(' '), reason: undefined }
      : { recommendation, links: [], reason: detail };
  });
}

export function reviewedPilot(text: string) {
  const report = JSON.parse(text.replace(/^\uFEFF/, ''));
  const body: Item[] = report?.humanBody;
  const elements: (Item & { url: string })[] = report?.elements;
  if (!Array.isArray(body) || body.length !== 150 || !Array.isArray(elements) || elements.length !== 37 ||
      hash(JSON.stringify([body, elements])) !== '36226d27730d4fd67674e7a10565fda414cc49c860e09d01e0dbb2f21dc164e2')
    throw new Error('Expected the original 150 Human Body and 37 Elements rows in science-pilot.json.');
  const decisions = pilotDecisions();
  const rows = body.map((row, i) => ({ ...row, ...decisions[i] }));
  // All 37 correct pairs repeat the same direction of recall as the earlier symbol batch.
  const repeats = elements.map(row => ({
    ...row, recommendation: 'Hold', links: [row.url],
    reason: 'The same symbol and answer were reviewed in science-follow-up.json.',
  }));
  return [...rows, ...repeats];
}
