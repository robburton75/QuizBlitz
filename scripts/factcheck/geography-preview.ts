/** Read-only preview. Only the pinned public catalogue is fetched, before opening SQL. */
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import { connect, readSettings } from '../db/lib/db';
import { parseCsv } from '../db/lib/parsers';
import { loadFactCheckConfig } from './config';
import { loadBankQuestions } from './db';
import { FactChecker } from './engine';
import { geographyCandidate, geographySearch } from './geography-search';

const dir = 'out/factcheck';
const source = 'https://raw.githubusercontent.com/datasets/world-cities/0cd5d68d725cfa71e28a4eca4408e2fabd4a5b0e/data/world-cities.csv';
const digest = 'b01e213681752f7f314abc04ba5810e9500627e78c14dfac526f568b2c4831fd';
const cache = dir + '/world-cities-b01e2136.csv';

async function catalogue() {
  fs.mkdirSync(dir, { recursive: true });
  const cached = fs.existsSync(cache);
  let data: Buffer;
  if (cached) data = fs.readFileSync(cache);
  else {
    console.log('Downloading the GeoNames city catalogue once (1.34 MB).');
    const response = await fetch(source, { signal: AbortSignal.timeout(90_000) });
    if (!response.ok) throw new Error('City catalogue HTTP ' + response.status);
    data = Buffer.from(await response.arrayBuffer());
  }
  if (createHash('sha256').update(data).digest('hex') !== digest)
    throw new Error('Unexpected city catalogue checksum. Inspect ' + (cached ? cache : source));
  const cities = parseCsv(data.toString('utf8'), ',').slice(1).map(row => row.cells);
  if (cities.length !== 34275 || cities.some(c => c.length !== 4 || !/^\d+$/.test(c[3])))
    throw new Error('Unexpected city catalogue layout.');
  if (!cached) fs.writeFileSync(cache, data);
  return cities;
}

async function main() {
  if (process.argv.length !== 2) throw new Error('Geography preview takes no arguments. It cannot approve questions.');
  const output = dir + '/geography-review.json';
  const cities = await catalogue();
  console.log('Indexing', cities.length, 'cities locally. No questions are sent out.');
  const search = geographySearch(cities);
  const cfg = loadFactCheckConfig();
  const checker = new FactChecker({ ...cfg, offline: true });
  const rows: NonNullable<ReturnType<typeof geographyCandidate>>[] = [];
  type Example = { id: number; topic: string; question: string; answer: string; wrongOptions: string[] };
  const topics = new Map<string, { scanned: number; skipped: number; forReview: number; unmatched: number; examples: Example[] }>();
  let afterId = 0, scanned = 0, skipped = 0;
  const { sql, pool } = await connect(readSettings());
  try {
    for (;;) {
      const page = await loadBankQuestions(sql, pool, {
        selection: 'unsupported', categories: ['GEOGRAPHY'], afterId, limit: 2000,
        staleDays: 180, timeSensitiveDays: cfg.build.staleAfterDays,
      });
      for (const q of page) {
        afterId = q.id;
        const topic = q.subCategory || 'Uncategorised';
        const group = topics.get(topic) ?? { scanned: 0, skipped: 0, forReview: 0, unmatched: 0, examples: [] as Example[] };
        topics.set(topic, group);
        scanned++;
        group.scanned++;
        const gate = await checker.check(q, true);
        if (gate.status !== 'Unsupported' || gate.timeSensitive || q.isTimeSensitive) {
          skipped++;
          group.skipped++;
          continue;
        }
        const row = geographyCandidate(q, search);
        if (row) {
          group.forReview++;
          rows.push(row);
        } else {
          group.unmatched++;
          group.examples.push({ id: q.id, topic, question: q.question, answer: q.answer, wrongOptions: q.wrongOptions ?? [] });
        }
      }
      if (page.length < 2000) break;
    }
  } finally {
    await pool.close();
  }

  // Spread examples across IDs within each topic so we see more than the first import.
  const groups = [...topics].sort((a, b) => b[1].unmatched - a[1].unmatched);
  const breakdown = groups.map(([topic, { scanned, skipped, forReview, unmatched }]) =>
    ({ topic, scanned, skipped, forReview, unmatched }));
  const sample = groups.flatMap(([, { examples }]) => {
    const n = Math.min(5, examples.length);
    return Array.from({ length: n }, (_, i) => examples[Math.floor((i + 0.5) * examples.length / n)]);
  }).slice(0, 100);
  const summary = { scanned, skipped, forReview: rows.length, unmatched: scanned - skipped - rows.length };
  fs.writeFileSync(output + '.tmp', JSON.stringify({
    review: 'Unverified leads only. Check every clue and option, especially namesakes, multiple rivers and changes since publication. The sample contains unmatched questions only.',
    source, credit: 'City extracts adapted from https://www.geonames.org/ via datasets/world-cities (https://creativecommons.org/licenses/by/4.0/). Other references linked on each row.',
    ...summary, breakdown, rows, sample,
  }, null, 2) + '\n');
  fs.renameSync(output + '.tmp', output);
  console.table(breakdown);
  console.table([summary]);
  console.log('No SQL changes. Review file:', output);
}

main().catch((err) => {
  console.error(err.message, err.cause?.message ?? '');
  process.exitCode = 1;
});
