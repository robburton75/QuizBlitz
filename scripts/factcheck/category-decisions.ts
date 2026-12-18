import { decisions, hash } from './review-file';

type Item = { id: number; topic: string; question: string; answer: string; wrongOptions: string[] };

// Each decision position belongs to exactly one ordered export.
const batches = [
  {
    exportHash: '806fe508839778f45f04a4a5ef3f419222992d2abcad6a0a93749810d9e8a200',
    decisionHash: '5e641026958f5411228376f89d6672823dcec17955fba261ad7291095dfdb07a',
  },
  {
    exportHash: 'a59e50a9596da062dec537e93dfb257719c2a1c16d1ffff05ec43ce235d23a9a',
    decisionHash: 'ef63f8f04ae736c91efed754bbe32ea10d8506e71af67c51455413c03449256c',
  },
  {
    exportHash: 'aa1e80b7a7453e0667feb69cf84d376f1b142b7e210e53a334931b6ec5a244ec',
    decisionHash: '2322ef10209ffd787eed48d1444d5ab70d2b9850c7b5f69b1ff474df6579e4a8',
  },
  {
    exportHash: '0a112613d11df45b17cd7fbb8a8bdcb1e9366771720c750b9e59b37e7ba6813c',
    decisionHash: '19bf3d92109c04796c476a8b36b90be94166a2950bdebeb529aba8e613a1a9c8',
  },
];

export const reviewedMythologyCount = batches.length;

export function mythologyName(batch: number) {
  return batch === 1 ? 'category-mythology' : 'category-mythology-' + batch;
}

function batchInfo(batch: number) {
  const info = batches[batch - 1];
  if (!info) throw new Error('No decisions for this Mythology batch.');
  return info;
}

export function mythologyDecisions(batch = 1) {
  return decisions(mythologyName(batch) + '.tsv', 250, batchInfo(batch).decisionHash);
}

export function reviewedMythology(text: string, batch = 1) {
  const info = batchInfo(batch);
  const report = JSON.parse(text.replace(/^\uFEFF/, ''));
  const rows: Item[] = report?.rows;
  if (report?.category !== 'MYTHOLOGY' || !Array.isArray(rows) || rows.length !== 250 ||
      hash(JSON.stringify([report.category, rows])) !== info.exportHash)
    throw new Error('Expected the original 250 questions in ' + mythologyName(batch) + '.json.');
  const checked = mythologyDecisions(batch);
  return rows.map((row, i) => ({ ...row, ...checked[i] }));
}

export function reviewedMythologyIds(read: (file: string) => string) {
  const ids = new Set<number>();
  for (let batch = 1; batch <= reviewedMythologyCount; batch++) {
    const text = read('out/factcheck/' + mythologyName(batch) + '.json');
    for (const row of reviewedMythology(text, batch)) ids.add(row.id);
  }
  return ids;
}
