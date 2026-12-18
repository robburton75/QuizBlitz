import { createHash } from 'node:crypto';
import fs from 'node:fs';

type Item = { id: number; topic: string; question: string; answer: string; wrongOptions: string[] };
const hash = (text: string) => createHash('sha256').update(text).digest('hex');

// Position numbers are specific to one ordered export. Normalise Windows line endings.
function decisions(file: string, count: number, digest: string) {
  const text = fs.readFileSync('scripts/factcheck/' + file, 'utf8')
    .trim().replace(/\r\n/g, '\n').split('\n').slice(1);
  if (text.length !== count || hash(text.join('\n')) !== digest)
    throw new Error('Science decisions have changed. Restore the reviewed ' + file + '.');
  return text.map((line, i) => {
    const [position, recommendation, detail] = line.split('\t');
    if (+position !== i + 1 || !detail || !['Hold', 'Approve'].includes(recommendation))
      throw new Error('Invalid Science decision at position ' + (i + 1));
    return recommendation === 'Approve'
      ? { recommendation, links: detail.split(' '), reason: undefined }
      : { recommendation, links: [], reason: detail };
  });
}

export function pilotDecisions() {
  return decisions('science-pilot.tsv', 150, '567f6b9587277848aee6ebc01166c3b870b1787026b3ab79355e31d25cb46f88');
}

// Each batch has a separate ordered export and matching decision file.
const batches = [
  {
    exportHash: '4539f9bc0ceaa6cafb69e09ebe3e4b1136a6ee15acf139fcf1acfab6d4f6f2d0',
    decisionHash: '208096c7de43e11811d0f5a4709de6fc30eabfeeecd8a7d52b188a68f45a3416',
  },
  {
    exportHash: '723132fe3b6e39fc8539a93f08f300a17bca46cbcc74b1822075f92dfbea845d',
    decisionHash: '44f1eb7d780b57390b15548a0857d31817a74a3bcc85a69eb265de4ff197ad31',
  },
  {
    exportHash: '320b09eaa91dc5097e0c5bc91de161b57686522460d9095eab6e8f2c0eeaf6c9',
    decisionHash: '639cb3ad445761169a35a25f1bb8b8881a010ab83985aa17f61cb70781ff1226',
  },
  {
    exportHash: 'a4febc6a5f7b187bb922e9729c29396bfff620ffdfa187ee2d71aeba503cca7e',
    decisionHash: '2004659aff3ae37c6dd05c525563a0dd9aea72fcc09c89efda040ca06fcd57e3',
  },
  {
    exportHash: '2297e4d958b748a4fd15bca91fbb0a81e4c5b0d12143aed0faf55b523f6b76e2',
    decisionHash: '263225f82fd76b2caaaa4569b40b49f848e9d1ae63513b1729c58fd21d312cfb',
  },
];

export function bodyName(batch: number) {
  return batch === 1 ? 'body' : 'body-' + batch;
}

export const reviewedBodyCount = batches.length;

function batchInfo(batch: number) {
  const info = batches[batch - 1];
  if (!info) throw new Error('No decisions for this Human Body batch.');
  return info;
}

export function bodyDecisions(batch = 1) {
  return decisions('science-' + bodyName(batch) + '.tsv', 250, batchInfo(batch).decisionHash);
}

export function reviewedBody(text: string, batch = 1) {
  const info = batchInfo(batch);
  const report = JSON.parse(text.replace(/^\uFEFF/, ''));
  const body: Item[] = report?.humanBody;
  if (!Array.isArray(body) || body.length !== 250 || !Array.isArray(report.elements) || report.elements.length !== 0 ||
      hash(JSON.stringify([body, report.elements])) !== info.exportHash)
    throw new Error('Expected the original 250 Human Body questions in science-' + bodyName(batch) + '.json.');
  const checked = bodyDecisions(batch);
  return body.map((row, i) => ({ ...row, ...checked[i] }));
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
