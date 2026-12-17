/** Read-only TV review. Close SQL before doing any catalogue work. */
import fs from 'node:fs';
import { connect, readSettings } from '../db/lib/db';
import { loadFactCheckConfig } from './config';
import { loadBankQuestions, type BankQuestion } from './db';
import { FactChecker } from './engine';
import { catalogue, showCredits, tvClient } from './tvmaze';
import { creditQueue, tvCandidate, tvSearch, type Credit } from './tv-search';

async function main() {
  if (process.argv.length !== 2) throw new Error('TV preview takes no arguments. It cannot approve questions.');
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
  console.log('Eligible questions', questions.length, 'Reading the TVmaze catalogue at up to one request per second.');
  const client = tvClient(cfg);
  const shows = await catalogue(client);
  const search = tvSearch(shows);
  const plans = questions.map(search).filter((p) => p !== undefined);
  const queue = creditQueue(plans);
  const limit = Math.min(queue.length, 600);
  console.log('Checking credits for', limit, 'of', queue.length, 'programmes. Only numeric IDs are requested.');
  const credits = new Map<number, Credit[]>();
  for (const id of queue.slice(0, limit)) {
    credits.set(id, await showCredits(client, id));
    if (credits.size % 25 === 0) console.log('Credit lookups', credits.size, 'of', limit);
  }

  const rows = plans.map((p) => tvCandidate(p, credits)).filter((r) => r !== undefined);
  const titles = rows.filter((r) => r.kind === 'Title').length;
  const summary = { scanned, skipped: scanned - questions.length, titles, people: rows.length - titles, forReview: rows.length };
  const output = 'out/factcheck/tv-review.json';
  fs.mkdirSync('out/factcheck', { recursive: true });
  fs.writeFileSync(output + '.tmp', JSON.stringify({
    review: 'All candidates remain held. Check dates, roles, remakes, all clues and options.',
    credit: 'Programme data from TVmaze, https://www.tvmaze.com/ (CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/). HTML removed and relevant credits selected.',
    shows: shows.length, creditLookups: limit, deferredLookups: queue.length - limit, ...summary, rows,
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
