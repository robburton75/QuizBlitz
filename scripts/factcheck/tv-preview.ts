/** Read-only TV review. Close SQL before doing any catalogue work. */
import fs from 'node:fs';
import { connect, readSettings } from '../db/lib/db';
import { loadFactCheckConfig } from './config';
import { loadBankQuestions, type BankQuestion } from './db';
import { FactChecker } from './engine';
import { catalogue, showCredits, tvClient } from './tvmaze';
import { reviewedTv } from './tv-decisions';
import { tvBatch, tvCandidate, tvSearch, type Credit } from './tv-search';
import { SourceUnavailable } from './types';

async function main() {
  const remaining = process.argv.length === 3 && process.argv[2] === '--remaining';
  if (process.argv.length !== 2 && !remaining) throw new Error('TV preview only accepts --remaining. It cannot approve questions.');
  const firstFile = 'out/factcheck/tv-review.json';
  const previous = remaining ? reviewedTv(fs.readFileSync(firstFile, 'utf8')) : undefined;
  const cfg = loadFactCheckConfig();
  const checker = new FactChecker({ ...cfg, offline: true });
  const questions: BankQuestion[] = [];
  let afterId = 0, scanned = 0;
  const { sql, pool } = await connect(readSettings());
  try {
    for (;;) {
      const page = await loadBankQuestions(sql, pool, {
        selection: 'unsupported', categories: ['TELEVISION'], afterId, limit: 2000,
        staleDays: 180, timeSensitiveDays: cfg.build.staleAfterDays,
      });
      for (const q of page) {
        afterId = q.id;
        if (q.subCategory !== 'TV Shows & Series') continue;
        scanned++;
        const gate = await checker.check(q, true);
        if (gate.status === 'Unsupported' && !gate.timeSensitive && !q.isTimeSensitive) questions.push(q);
      }
      if (page.length < 2000) break;
    }
  } finally {
    await pool.close();
  }
  if (!questions.length) throw new Error('No eligible TV questions. No SQL changes or new report.');
  console.log('Eligible questions', questions.length);
  const client = tvClient(cfg);
  // Never refresh the original index or the first 600 credits during a continuation.
  const snapshot = remaining ? tvClient({ ...cfg, offline: true, cacheDays: Infinity }) : client;
  if (remaining) console.log('Checking the original TVmaze cache locally. Keep the index and first 600 credits available.');
  const cacheError = (err: unknown): never => {
    if (remaining && err instanceof SourceUnavailable)
      throw new Error('Missing original TVmaze data. Restore the first scan’s TVmaze cache and retry --remaining. No report changed.');
    throw err;
  };
  const shows = await catalogue(snapshot, remaining ? 88316 : undefined).catch(cacheError);
  const { plans, ids, priorIds, deferred } = tvBatch(questions, tvSearch(shows), previous);
  const credits = new Map<number, Credit[]>();
  // A remake or rival option may span both batches. Require the earlier evidence too.
  for (const id of priorIds) credits.set(id, await showCredits(snapshot, id).catch(cacheError));
  console.log('Checking credits for', ids.length, 'programmes. Only numeric IDs are requested, at most once per second.');
  for (const [i, id] of ids.entries()) {
    credits.set(id, await showCredits(client, id));
    if ((i + 1) % 25 === 0 || i + 1 === ids.length) console.log('Credit lookups', i + 1, 'of', ids.length);
  }

  const rows = plans.map((p) => tvCandidate(p, credits)).filter((r) => r !== undefined);
  const titles = rows.filter((r) => r.kind === 'Title').length;
  const summary = { scanned, skipped: scanned - questions.length, titles, people: rows.length - titles, forReview: rows.length };
  const output = remaining ? 'out/factcheck/tv-remaining.json' : firstFile;
  fs.mkdirSync('out/factcheck', { recursive: true });
  fs.writeFileSync(output + '.tmp', JSON.stringify({
    review: 'All candidates remain held. Check dates, roles, remakes, all clues and options.',
    credit: 'Programme data from TVmaze, https://www.tvmaze.com/ (CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/). HTML removed and relevant credits selected.',
    shows: shows.length, creditLookups: ids.length, deferredLookups: deferred,
    ...(remaining && { previousLookups: priorIds.length, programmeIds: ids }), ...summary, rows,
  }, null, 2) + '\n');
  fs.renameSync(output + '.tmp', output);
  console.table([summary]);
  console.log('TVmaze requests', client.stats.requests, 'cache hits', client.stats.cacheHits);
  console.log('No SQL changes. Review file:', output);
}

main().catch((err) => {
  console.error(err.message);
  process.exitCode = 1;
});
