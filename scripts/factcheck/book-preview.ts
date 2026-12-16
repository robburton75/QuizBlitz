/** Read-only Books & Authors preview. No SQL writes or per-question web requests. */
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { connect, readSettings } from '../db/lib/db';
import { bookCandidate, bookSearch, type Book } from './book-search';
import { loadFactCheckConfig } from './config';
import { loadBankQuestions } from './db';
import { FactChecker } from './engine';

const dir = 'out/factcheck';
const source = 'https://www.cs.cmu.edu/~dbamman/data/booksummaries.tar.gz';
const digest = '2593556158192774816102d1463565ad0e905e45f339976775fbc858ccf5e764';
const cache = dir + '/booksummaries-25935561.tar.gz';

async function catalogue(): Promise<Book[]> {
  fs.mkdirSync(dir, { recursive: true });
  const cached = fs.existsSync(cache);
  let data: Buffer;
  if (cached) data = fs.readFileSync(cache);
  else {
    console.log('Downloading the CMU Book Summary Dataset once (17 MB).');
    const response = await fetch(source, { signal: AbortSignal.timeout(120_000) });
    if (!response.ok) throw new Error('Book catalogue HTTP ' + response.status);
    data = Buffer.from(await response.arrayBuffer());
  }
  if (createHash('sha256').update(data).digest('hex') !== digest)
    throw new Error('Unexpected book catalogue checksum. Inspect ' + (cached ? cache : source));
  if (!cached) fs.writeFileSync(cache, data);

  // The exact archive above has a directory, README and TSV. Read the TSV in memory,
  // without extracting paths to disk or needing a Windows tar executable.
  const archive = gunzipSync(data);
  const header = 2048;
  const name = archive.toString('ascii', header, header + 100).split('\0')[0];
  const size = parseInt(archive.toString('ascii', header + 124, header + 136), 8);
  if (name !== 'booksummaries/booksummaries.txt' || size !== 43461583)
    throw new Error('Unexpected book archive layout.');
  return archive.toString('utf8', header + 512, header + 512 + size).trimEnd().split('\n').map((line) => {
    const [page, , title, author, date, , plot] = line.split('\t');
    return { page, title, author, date, plot };
  });
}

async function main() {
  if (process.argv.length !== 2) throw new Error('Book preview takes no arguments. It cannot approve questions.');
  const output = dir + '/book-review.json';
  const books = await catalogue();
  console.log('Indexing', books.length, 'books locally. No questions are sent out.');
  const search = bookSearch(books);
  const cfg = loadFactCheckConfig();
  const checker = new FactChecker({ ...cfg, offline: true });
  const rows: NonNullable<ReturnType<typeof bookCandidate>>[] = [];
  let afterId = 0, scanned = 0, skipped = 0;
  const { sql, pool } = await connect(readSettings());
  try {
    for (;;) {
      const page = await loadBankQuestions(sql, pool, {
        selection: 'unsupported', categories: ['LITERATURE'], afterId, limit: 2000,
        staleDays: 180, timeSensitiveDays: cfg.build.staleAfterDays,
      });
      for (const q of page) {
        afterId = q.id;
        if (q.subCategory !== 'Books & Authors') continue;
        scanned++;
        const gate = await checker.check(q, true);
        if (gate.status !== 'Unsupported' || gate.timeSensitive || q.isTimeSensitive) {
          skipped++;
          continue;
        }
        const row = bookCandidate(q, search);
        if (row) rows.push(row);
      }
      if (page.length < 2000) break;
    }
  } finally {
    await pool.close();
  }

  const titles = rows.filter((r) => r.kind === 'Title').length;
  const summary = { scanned, skipped, titles, authors: rows.length - titles, forReview: rows.length };
  fs.writeFileSync(output, JSON.stringify({
    review: 'Unverified. Check every clue, date, relationship and option. Matched words are plot clues only.',
    source, credit: 'CMU Book Summary Dataset (2012 Wikipedia snapshot, Freebase metadata), CC BY-SA 3.0.',
    ...summary, rows,
  }, null, 2) + '\n');
  console.table([summary]);
  console.log('No SQL changes. Review file:', output);
}

main().catch((err) => {
  console.error(err.message, err.cause?.message ?? '');
  process.exitCode = 1;
});
