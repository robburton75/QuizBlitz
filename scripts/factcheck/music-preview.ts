/** Read-only scan of Songs & Artists. Only fixed archive URLs are requested. */
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import { connect, readSettings } from '../db/lib/db';
import { loadFactCheckConfig } from './config';
import { loadBankQuestions } from './db';
import { FactChecker } from './engine';
import { chartCredits, musicCandidate, musicSearch } from './music-search';

const dir = 'out/factcheck';
const revision = '33bcad25b595f350de82649675e3cc6e89b391c0';
const hashes = {
  'hot-100': '78cf436e5c84e55e3a3ea54536c33bda985bc3acdb5d47cdb85f74b5910507bd',
  'billboard-200': '2bbb6a7870985526a7874d1cd023e22d58251fb0b6e2479331fe23434f198f0c',
};

async function archive(chart: keyof typeof hashes) {
  const cache = dir + '/' + chart + '-' + revision.slice(0, 8) + '.csv';
  const cached = fs.existsSync(cache);
  let data: Buffer;
  if (cached) data = fs.readFileSync(cache);
  else {
    console.log('Downloading the UT Data archive once:', chart);
    const url = `https://raw.githubusercontent.com/utdata/rwd-billboard-data/${revision}/data-out/${chart}-current.csv`;
    const response = await fetch(url, { signal: AbortSignal.timeout(180_000) });
    if (!response.ok) throw new Error(chart + ' HTTP ' + response.status);
    data = Buffer.from(await response.arrayBuffer());
  }
  if (createHash('sha256').update(data).digest('hex') !== hashes[chart])
    throw new Error('Unexpected archive checksum. Inspect ' + (cached ? cache : chart));
  if (!cached) fs.writeFileSync(cache, data);
  return chartCredits(chart, data.toString('utf8'));
}

async function main() {
  if (process.argv.length !== 2) throw new Error('Music preview takes no arguments. It cannot approve questions.');
  fs.mkdirSync(dir, { recursive: true });
  const singles = await archive('hot-100');
  const albums = await archive('billboard-200');
  console.log('Indexing US song and album credits locally. No questions are sent out.');
  const search = musicSearch((function* () { yield* singles; yield* albums; })());
  const cfg = loadFactCheckConfig();
  const checker = new FactChecker({ ...cfg, offline: true });
  const rows: NonNullable<ReturnType<typeof musicCandidate>>[] = [];
  let afterId = 0, scanned = 0, skipped = 0;
  const { sql, pool } = await connect(readSettings());
  try {
    for (;;) {
      const page = await loadBankQuestions(sql, pool, {
        selection: 'unsupported', categories: ['MUSIC'], afterId, limit: 2000,
        staleDays: 180, timeSensitiveDays: cfg.build.staleAfterDays,
      });
      for (const q of page) {
        afterId = q.id;
        if (q.subCategory !== 'Songs & Artists') continue;
        scanned++;
        const gate = await checker.check(q, true);
        if (gate.status !== 'Unsupported' || gate.timeSensitive || q.isTimeSensitive) {
          skipped++;
          continue;
        }
        const row = musicCandidate(q, search);
        if (row) rows.push(row);
      }
      if (page.length < 2000) break;
    }
  } finally {
    await pool.close();
  }

  const titles = rows.filter((r) => r.kind === 'Title').length;
  const otherCredits = rows.filter((r) => r.otherCredits).length;
  const summary = { scanned, skipped, titles, artists: rows.length - titles, otherCredits, forReview: rows.length };
  const output = dir + '/music-review.json';
  fs.writeFileSync(output, JSON.stringify({
    review: 'Unverified title and performer pairs. Check other credits, covers, dates, every clue and all options.',
    credit: 'UT Data archive of US Billboard Hot 100 and Billboard 200. Week and rank describe one chart appearance only.',
    source: 'https://github.com/utdata/rwd-billboard-data/tree/' + revision + '/data-out',
    ...summary, rows,
  }, null, 2) + '\n');
  console.table([summary]);
  console.log('No SQL changes. Review file:', output);
}

main().catch((err) => {
  console.error(err.message, err.cause?.message ?? '');
  process.exitCode = 1;
});
