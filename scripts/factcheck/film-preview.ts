/** Read-only search of the held Film bank. Nothing here can record a verification. */
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import { connect, readSettings } from '../db/lib/db';
import { loadFactCheckConfig } from './config';
import { loadBankQuestions } from './db';
import { FactChecker } from './engine';
import { filmCandidate, filmSearch, firstFilmReview, sampleFilmReview, sampleRemaining, type Film } from './film-search';

const dir = 'out/factcheck';
const cache = dir + '/movies-cef043a.json';
const report = dir + '/film-review.json';
const source = 'https://raw.githubusercontent.com/prust/wikipedia-movie-data/cef043a7263498604cd4b26feb84af059a950391/movies.json';
const digest = '8d9311c57b1fcfbec906e475c4e2191d3e9de58d0622ad41605ed0121a6b889f';

async function catalogue(): Promise<Film[]> {
  fs.mkdirSync(dir, { recursive: true });
  const cached = fs.existsSync(cache);
  let data: Buffer;
  if (cached) data = fs.readFileSync(cache);
  else {
    console.log('Downloading the public film catalogue once (26 MB).');
    const response = await fetch(source, { signal: AbortSignal.timeout(120_000) });
    if (!response.ok) throw new Error('Film catalogue HTTP ' + response.status);
    data = Buffer.from(await response.arrayBuffer());
  }
  if (createHash('sha256').update(data).digest('hex') !== digest)
    throw new Error('Unexpected film catalogue checksum. Inspect ' + (cached ? cache : source));
  if (!cached) fs.writeFileSync(cache, data);
  return JSON.parse(data.toString('utf8'));
}

async function main() {
  const sample = process.argv[2] === '--sample-rest';
  const remaining = process.argv[2] === '--remaining';
  if (process.argv.length > (sample || remaining ? 3 : 2))
    throw new Error('Use no arguments, --sample-rest, or --remaining.');
  const sampleFile = dir + '/film-sample.json';
  const reviewed = new Set<number>();
  if (sample || remaining) {
    for (const r of firstFilmReview(fs.readFileSync(report, 'utf8'))) reviewed.add(r.id);
  }
  if (remaining) {
    for (const r of sampleFilmReview(fs.readFileSync(sampleFile, 'utf8'))) reviewed.add(r.id);
  }
  const output = remaining ? dir + '/film-remaining.json' : sample ? sampleFile : report;
  const films = await catalogue();
  const search = filmSearch(films);
  const cfg = loadFactCheckConfig();
  const checker = new FactChecker({ ...cfg, offline: true });
  console.log('Searching', films.length, 'films locally. No questions are sent out.');
  const matches: NonNullable<ReturnType<typeof filmCandidate>>[] = [];
  let afterId = 0, scanned = 0;
  const { sql, pool } = await connect(readSettings());
  try {
    for (;;) {
      const page = await loadBankQuestions(sql, pool, {
        selection: 'unsupported', categories: ['FILM'], afterId, limit: 2000,
        staleDays: 180, timeSensitiveDays: cfg.build.staleAfterDays,
      });
      for (const q of page) {
        scanned++;
        afterId = q.id;
        const gate = await checker.check(q, true);
        if (gate.status !== 'Unsupported' || gate.timeSensitive) continue;
        const candidate = filmCandidate(q, search);
        if (candidate) matches.push(candidate);
      }
      if (page.length < 2000) break;
    }
  } finally {
    await pool.close();
  }

  // Put the records with the fewest missing words first. Evidence still needs checking.
  matches.sort((a, b) => a.missing.length - b.missing.length || b.matched.length - a.matched.length);
  const rest = matches.filter((q) => !reviewed.has(Number(q.id)));
  // A compact export keeps the URL and the exact question and options. The full
  // catalogue remains in the local cache instead of copying its text into every row.
  const rows = remaining
    ? rest.map(({ id, question, answer, wrongOptions, year, url }) => ({ id, question, answer, wrongOptions, year, url }))
    : sample ? sampleRemaining(matches, reviewed) : matches.slice(0, 100);
  const summary = { scanned, titleMatches: matches.length,
    ...(sample || remaining ? { remaining: rest.length } : {}), included: rows.length };
  fs.writeFileSync(output, JSON.stringify({
    review: remaining ? 'Unreviewed. All remain held. Check wording and options before approval.'
      : 'Held. Check every clue, relation and option before approval. Missing lists unmatched search terms only.',
    source, credit: 'Wikipedia contributors, CC BY-SA. Article links on each row.', ...summary, rows,
  }, null, 2) + '\n');
  console.table([summary]);
  console.log('No SQL changes. Review file:', output);
}

main().catch((err) => {
  console.error(err.message);
  process.exitCode = 1;
});
