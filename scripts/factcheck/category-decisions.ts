import { decisions, hash } from './review-file';

type Item = { id: number; topic: string; question: string; answer: string; wrongOptions: string[] };
export const mythologyFile = 'out/factcheck/category-mythology.json';

export function mythologyDecisions() {
  return decisions('category-mythology.tsv', 250, '5e641026958f5411228376f89d6672823dcec17955fba261ad7291095dfdb07a');
}

export function reviewedMythology(text: string) {
  const report = JSON.parse(text.replace(/^\uFEFF/, ''));
  const rows: Item[] = report?.rows;
  if (report?.category !== 'MYTHOLOGY' || !Array.isArray(rows) || rows.length !== 250 ||
      hash(JSON.stringify([report.category, rows])) !== '806fe508839778f45f04a4a5ef3f419222992d2abcad6a0a93749810d9e8a200')
    throw new Error('Expected the original 250 questions in ' + mythologyFile + '.');
  const checked = mythologyDecisions();
  return rows.map((row, i) => ({ ...row, ...checked[i] }));
}
