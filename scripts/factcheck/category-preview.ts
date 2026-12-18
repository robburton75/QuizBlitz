/** Sample a category for review. Read-only, with local checks only. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { connect, readSettings } from '../db/lib/db';
import { mythologyName, reviewedMythologyCount, reviewedMythologyIds } from './category-decisions';
import { loadFactCheckConfig } from './config';
import { loadBankQuestions } from './db';
import { FactChecker } from './engine';
import { scienceSample } from './science-search';

async function main() {
  const { values } = parseArgs({ options: { category: { type: 'string' }, next: { type: 'boolean' } } });
  const category = values.category?.trim().toUpperCase();
  if (!category || !/^[A-Z][A-Z0-9_]{0,63}$/.test(category))
    throw new Error('Supply a stock category code, for example --category MYTHOLOGY.');

  if (values.next && category !== 'MYTHOLOGY')
    throw new Error('Only MYTHOLOGY has reviewed samples for --next.');
  const name = values.next ? mythologyName(reviewedMythologyCount + 1) : 'category-' + category.toLowerCase();
  const output = 'out/factcheck/' + name + '.json';
  if (!values.next && category === 'MYTHOLOGY' && fs.existsSync(output))
    throw new Error('Keeping the original Mythology export. Use --next for the next sample.');
  const previous = values.next ? reviewedMythologyIds(file => fs.readFileSync(file, 'utf8')) : new Set<number>();

  const cfg = loadFactCheckConfig();
  const checker = new FactChecker({ ...cfg, offline: true });
  const eligible = [];
  let afterId = 0, scanned = 0;
  const { sql, pool } = await connect(readSettings());
  try {
    for (;;) {
      const page = await loadBankQuestions(sql, pool, {
        selection: 'unsupported', categories: [category], afterId, limit: 2000,
        staleDays: 180, timeSensitiveDays: cfg.build.staleAfterDays,
      });
      for (const q of page) {
        afterId = q.id;
        scanned++;
        if (previous.has(q.id)) continue;
        const gate = await checker.check(q, true);
        if (gate.status !== 'Unsupported' || gate.timeSensitive || q.isTimeSensitive) continue;
        eligible.push({ id: q.id, topic: q.subCategory ?? null, question: q.question,
          answer: q.answer, wrongOptions: q.wrongOptions ?? [] });
      }
      if (page.length < 2000) break;
    }
  } finally {
    await pool.close();
  }
  if (!eligible.length) throw new Error('No eligible questions for ' + category + '. No file written.');
  const rows = scienceSample(eligible, 250);
  const report = { review: 'Unverified questions for review only.', category, scanned,
    skipped: scanned - eligible.length, eligible: eligible.length, rows };
  fs.mkdirSync('out/factcheck', { recursive: true });
  fs.writeFileSync(output + '.tmp', JSON.stringify(report, null, 2) + '\n');
  fs.renameSync(output + '.tmp', output);
  console.log('Sampled', rows.length, 'of', eligible.length, 'eligible questions. No SQL changes.', output);
}

main().catch(err => {
  console.error(err.message);
  process.exitCode = 1;
});
