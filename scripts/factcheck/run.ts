/**
 * Fact-checks questions against open reference sources (see database/FACTCHECK.md).
 *
 *   npm run factcheck                                   check the bank: new, stale and previously unreachable questions
 *   npm run factcheck -- --category GEOGRAPHY --limit 500
 *   npm run factcheck -- --only unsupported             read-only scan using local reference tables
 *   npm run factcheck -- --only failed                  re-check Disputed / Unconfirmed / NotFound / SourceError
 *   npm run factcheck -- --ids 12,40 --dry-run          check, print, save nothing
 *   npm run factcheck -- --file questions.csv           check a question file before importing it (no database)
 *
 * Options: --only due|unchecked|failed|unsupported|all, --stale-days 180, --report <file.csv>, --concurrency 4, --offline (local
 * checks only), --quiet. Results go to the database (content.vFactCheckQueue lists what needs a review) and,
 * with --report or --file, to a CSV.
 */
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { connect, readSettings } from '../db/lib/db';
import { decodeText, pickParser, tidyQuestions } from '../db/lib/parsers';
import { batchId } from '../youtube/core';
import { loadFactCheckConfig } from './config';
import { loadBankQuestions, recordChecks, type Selection } from './db';
import { FactChecker, mapLimit, type CheckOutcome } from './engine';
import { tally, writeReport, type ReportRow } from './report';
import type { CheckInput } from './types';

const HELP = `Usage: npm run factcheck -- [--only due|unchecked|failed|unsupported|all] [--category CODE,CODE] [--ids 1,2]
                         [--youtube-batch UUID] [--limit N] [--stale-days 180] [--dry-run] [--report file.csv] [--concurrency 4] [--offline]
       npm run factcheck -- --file questions.csv [--report file.csv]
       --only unsupported always runs a read-only local preview of stored Unsupported questions.`;

const SHOW = new Set(['Disputed', 'Unconfirmed']);

const main = async () => {
  const { values } = parseArgs({
    options: {
      only: { type: 'string', default: 'due' },
      category: { type: 'string' },
      ids: { type: 'string' },
      'youtube-batch': { type: 'string' },
      limit: { type: 'string' },
      'stale-days': { type: 'string', default: '180' },
      'dry-run': { type: 'boolean', default: false },
      report: { type: 'string' },
      file: { type: 'string', multiple: true },
      concurrency: { type: 'string' },
      offline: { type: 'boolean', default: false },
      quiet: { type: 'boolean', default: false },
      help: { type: 'boolean', default: false },
    },
  });
  if (values.help) return console.log(HELP);
  const youtubeBatch = values['youtube-batch'];
  if (youtubeBatch !== undefined) {
    batchId(youtubeBatch);
    if (values.file || values.ids !== undefined) throw new Error('Use --youtube-batch without --file or --ids');
  }
  const scan = values.only === 'unsupported';
  if (scan && values.ids !== undefined && !/^\d+(,\d+)*$/.test(values.ids)) throw new Error('Use comma-separated numeric --ids');
  if (scan && values.file) throw new Error('Unsupported is a stored bank status. Omit --file.');
  if (scan && values.limit !== undefined && (!Number.isSafeInteger(Number(values.limit)) || Number(values.limit) < 1))
    throw new Error('--limit must be a positive integer');
  if (values.offline || scan) process.env.FACTCHECK_OFFLINE = '1';
  if (!['due', 'unchecked', 'failed', 'unsupported', 'all'].includes(values.only!)) throw new Error('--only must be due, unchecked, failed, unsupported or all');

  const cfg = loadFactCheckConfig();
  const checker = new FactChecker(cfg);
  const concurrency = Number(values.concurrency ?? cfg.concurrency);
  const missingKeys = (['tmdb', 'omdb'] as const).filter((k) => cfg.sources[k].enabled && !cfg.keys[k]);
  if (!scan && missingKeys.length && !values.quiet)
    console.log(`(No ${missingKeys.map((k) => k.toUpperCase()).join(' / ')} key set: those checks fall back to Wikidata. See database/FACTCHECK.md.)`);

  const started = Date.now();
  let done = 0;
  const progress = (total: number) => {
    done++;
    if (!values.quiet && process.stdout.isTTY && (done % 25 === 0 || done === total))
      process.stdout.write(`\r  checked ${done}/${total}`);
  };
  const printLine = (id: string | number, q: CheckInput, o: CheckOutcome) => {
    if (values.quiet || !SHOW.has(o.status)) return;
    if (process.stdout.isTTY) process.stdout.write('\r');
    console.log(`  ${o.status.padEnd(11)} #${id}  ${q.question}  [${q.answer}]\n              ${o.detail ?? ''}${o.sourceUrl ? `  ${o.sourceUrl}` : ''}`);
  };

  /* ---- Files: check before importing, nothing is saved ---------------------------------------- */
  if (values.file?.length) {
    const rows: ReportRow[] = [];
    for (const file of values.file) {
      const { text } = decodeText(fs.readFileSync(file));
      const parsed = pickParser(file, text)(text, path.basename(file));
      tidyQuestions(parsed.questions);
      const questions = parsed.questions.filter((q) => q.question && q.correctAnswer);
      console.log(`${path.basename(file)}: ${questions.length} question(s)`);
      done = 0;
      const outcomes = await mapLimit(questions, concurrency, async (q) => {
        const input: CheckInput = {
          question: q.question!,
          answer: q.correctAnswer!,
          wrongOptions: q.options.filter((o) => o !== q.correctAnswer),
          category: q.category,
          subCategory: q.subCategory,
        };
        const o = await checker.check(input);
        progress(questions.length);
        printLine(q.sourceRef ?? q.row, input, o);
        rows.push({ id: q.sourceRef ?? `${path.basename(file)}:${q.row}`, question: input.question, answer: input.answer, category: q.category, outcome: o });
        return o;
      });
      if (process.stdout.isTTY && !values.quiet) process.stdout.write('\n');
      console.log(`  ${tally(outcomes)}`);
    }
    const report = values.report ?? path.join('out', 'factcheck', `factcheck-${new Date().toISOString().slice(0, 10)}.csv`);
    writeReport(report, rows);
    console.log(`Report: ${report}`);
    for (const line of checker.summary()) console.log(`  ${line}`);
    process.exit(rows.some((r) => r.outcome.status === 'Disputed') ? 2 : 0);
  }

  /* ---- The bank ----------------------------------------------------------------------------------- */
  const { sql, pool } = await connect(readSettings());
  try {
    const options = {
      selection: values.only as Selection,
      youtubeBatch,
      categories: values.category?.split(',').map((s) => s.trim()).filter(Boolean),
      ids: values.ids?.split(',').map(Number).filter(Number.isFinite),
      staleDays: Number(values['stale-days']),
      timeSensitiveDays: cfg.build.staleAfterDays,
      limit: values.limit ? Number(values.limit) : undefined,
    };

    // A preview only, even without --dry-run. Page through the bank, keep just the matches.
    if (scan) {
      const rows: ReportRow[] = [];
      const remaining = new Map<string, number>();
      let afterId = 0, scanned = 0;
      console.log('Scanning active Unsupported questions locally (read-only).');
      while (scanned < (options.limit ?? Infinity)) {
        const limit = Math.min(4000, (options.limit ?? Infinity) - scanned);
        const page = await loadBankQuestions(sql, pool, { ...options, afterId, limit });
        for (const q of page) {
          const outcome = await checker.check(q, true);
          if (outcome.checker.startsWith('reference:')) {
            rows.push({ id: q.id, question: q.question, answer: q.answer, category: q.category, outcome,
              videoId: q.videoId, importSourceUrl: q.importSourceUrl, note: 'Preview only. Stored status remains Unsupported.' });
          } else {
            const topic = [q.category, q.subCategory].filter(Boolean).join(' / ');
            remaining.set(topic, (remaining.get(topic) ?? 0) + 1);
          }
          afterId = q.id;
        }
        scanned += page.length;
        if (!values.quiet) console.log(`  scanned ${scanned}, matched ${rows.length}`);
        if (page.length < limit) break;
      }
      const verified = rows.filter((r) => r.outcome.status === 'Verified');
      console.log(`Scanned ${scanned}. Verified candidates ${verified.length}. Review ${rows.length - verified.length}. No local match ${scanned - rows.length}. No SQL changes.`);
      const counts = new Map<string, number>();
      for (const r of verified) counts.set(r.outcome.checker, (counts.get(r.outcome.checker) ?? 0) + 1);
      console.table([...counts].map(([Rule, Candidates]) => ({ Rule, Candidates })));
      console.table([...remaining].sort((a, b) => b[1] - a[1]).slice(0, 10).map(([Topic, Unmatched]) => ({ Topic, Unmatched })));
      const report = values.report ?? path.join('out', 'factcheck', 'unsupported-preview.csv');
      writeReport(report, rows, youtubeBatch !== undefined);
      console.log(`Matched questions only: ${report}`);
      return;
    }

    const questions = await loadBankQuestions(sql, pool, options);
    console.log(`Checking ${questions.length} question(s)${values['dry-run'] ? ' (dry run: nothing is saved)' : ''}.`);

    const rows: ReportRow[] = [];
    const pending: Parameters<typeof recordChecks>[2] = [];
    const flush = async () => {
      if (!values['dry-run'] && pending.length) await recordChecks(sql, pool, pending.splice(0), 'bank');
    };
    const outcomes = await mapLimit(questions, concurrency, async (q) => {
      const o = await checker.check(q);
      progress(questions.length);
      printLine(q.id, q, o);
      rows.push({ id: q.id, question: q.question, answer: q.answer, category: q.category, outcome: o,
        videoId: q.videoId, importSourceUrl: q.importSourceUrl });
      pending.push({ questionId: q.id, outcome: o, answer: q.answer });
      if (pending.length >= 200) await flush();
      return o;
    });
    await flush();
    if (process.stdout.isTTY && !values.quiet) process.stdout.write('\n');

    console.log(`\n${tally(outcomes)}  (${Math.round((Date.now() - started) / 1000)}s)`);
    for (const line of checker.summary()) console.log(`  ${line}`);
    if (values.report) {
      writeReport(values.report, rows, youtubeBatch !== undefined);
      console.log(`Report: ${values.report}`);
    }
    const toReview = outcomes.filter((o) => SHOW.has(o.status)).length;
    if (toReview && !values['dry-run'])
      console.log(`\n${toReview} question(s) to review: SELECT * FROM content.vFactCheckQueue ORDER BY Priority, Category;`);
  } finally {
    await pool.close();
  }
};

main().catch((err) => {
  console.error(`Fact check failed: ${(err as Error).message}`);
  process.exit(1);
});
