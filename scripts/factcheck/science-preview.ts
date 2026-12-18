/** Review candidates only. No SQL writes or online question lookups. */
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import { inflateRawSync } from 'node:zlib';
import { connect, readSettings } from '../db/lib/db';
import { loadFactCheckConfig } from './config';
import { loadBankQuestions } from './db';
import { FactChecker } from './engine';
import { bodyName, reviewedBody, reviewedBodyCount, reviewedPilot } from './science-pilot';
import { reviewedScience } from './science-decisions';
import { parseNouns, scienceCandidate, scienceFollowUp, sciencePilotSymbols, scienceSample, scienceSearch } from './science-search';

const dir = 'out/factcheck';
const source = 'https://raw.githubusercontent.com/nltk/nltk_data/550b6625bcef1f2abff2ff770a5a0d272c9c6b2a/packages/corpora/wordnet.zip';
const digest = 'cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59';
const cache = dir + '/wordnet-cbda5ea6.zip';

async function dictionary() {
  const cached = fs.existsSync(cache);
  let data: Buffer;
  if (cached) data = fs.readFileSync(cache);
  else {
    console.log('Downloading Princeton WordNet 3.0 once (10.8 MB).');
    const response = await fetch(source, { signal: AbortSignal.timeout(120_000) });
    if (!response.ok) throw new Error('WordNet HTTP ' + response.status);
    data = Buffer.from(await response.arrayBuffer());
  }
  if (createHash('sha256').update(data).digest('hex') !== digest)
    throw new Error('Unexpected WordNet checksum. Inspect ' + (cached ? cache : source));

  // Only these two raw DEFLATE blocks in the hash-checked archive. No ZIP paths are extracted.
  const block = (offset: number, size: number, length: number) => {
    const bytes = inflateRawSync(data.subarray(offset, offset + size), { maxOutputLength: length });
    if (bytes.length !== length) throw new Error('Unexpected WordNet archive layout.');
    return bytes.toString('utf8');
  };
  const license = block(2577724, 807, 1625);
  const nouns = parseNouns(block(4606120, 4595278, 15300280));
  if (nouns.length !== 82115 || !license.includes('Princeton University')) throw new Error('Invalid WordNet data.');
  if (!cached) fs.writeFileSync(cache, data);
  return { nouns, license };
}

async function main() {
  const mode = process.argv[2];
  const modes = Array.from({ length: reviewedBodyCount + 1 }, (_, i) => '--' + bodyName(i + 1));
  const number = mode ? modes.indexOf(mode) + 1 : 0;
  const followUp = mode === '--follow-up', pilot = mode === '--pilot', body = number > 0;
  if (process.argv.length > 3 || (mode !== undefined && !followUp && !pilot && !body))
    throw new Error('Science preview accepts one of --follow-up, --pilot, ' + modes.join(', ') + ' and cannot approve questions.');
  fs.mkdirSync(dir, { recursive: true });
  const output = dir + '/science-' + (mode?.slice(2) ?? 'review') + '.json';
  // Exclude every prior decision, including questions held back for future correction.
  const prior = new Set<number>();
  if (pilot || body) {
    for (const row of reviewedScience(fs.readFileSync(dir + '/science-review.json', 'utf8')).rows) prior.add(row.id);
  }
  if (body) {
    for (const row of reviewedPilot(fs.readFileSync(dir + '/science-pilot.json', 'utf8'))) prior.add(row.id);
  }
  for (let i = 1; i < number; i++) {
    const text = fs.readFileSync(dir + '/science-' + bodyName(i) + '.json', 'utf8');
    for (const row of reviewedBody(text, i)) prior.add(row.id);
  }
  const { nouns, license } = mode ? { nouns: [], license: undefined } : await dictionary();
  if (!mode) console.log('Indexing', nouns.length, 'definitions locally. No questions are sent out.');
  const search = body ? undefined : pilot ? sciencePilotSymbols() : followUp ? scienceFollowUp() : scienceSearch(nouns);
  const cfg = loadFactCheckConfig();
  const checker = new FactChecker({ ...cfg, offline: true });
  const rows: NonNullable<ReturnType<typeof scienceCandidate>>[] = [];
  type Example = { id: number; topic: string; question: string; answer: string; wrongOptions: string[] };
  const topics = new Map<string, { scanned: number; skipped: number; forReview: number; unmatched: number; examples: Example[] }>();
  let afterId = 0, scanned = 0, skipped = 0;
  const { sql, pool } = await connect(readSettings());
  try {
    for (;;) {
      const page = await loadBankQuestions(sql, pool, {
        selection: 'unsupported', categories: ['SCIENCE'], afterId, limit: 2000,
        staleDays: 180, timeSensitiveDays: cfg.build.staleAfterDays,
      });
      for (const q of page) {
        afterId = q.id;
        const topic = q.subCategory || 'Uncategorised';
        if (prior.has(q.id)) continue;
        if ((body || pilot) && topic !== 'Human Body' && !(pilot && topic === 'Elements')) continue;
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
        const row = search && !(pilot && topic === 'Human Body') ? scienceCandidate(q, search) : undefined;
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

  function save(report: object) {
    fs.writeFileSync(output + '.tmp', JSON.stringify(report, null, 2) + '\n');
    fs.renameSync(output + '.tmp', output);
    console.log('No SQL changes. Review file:', output);
  }

  if (pilot || body) {
    const pool = topics.get('Human Body')?.examples ?? [];
    const humanBody = scienceSample(pool, body ? 250 : 150);
    const counts = { scanned, skipped, bodyPool: pool.length, bodySample: humanBody.length, symbols: rows.length };
    save({
      review: body ? 'Unverified Human Body questions sampled by ID. No answers have been checked.'
        : 'Unverified. Human Body is sampled by ID without checking the answers. Symbol matches also need review.',
      ...counts, humanBody, elements: rows,
    });
    console.table([counts]);
    return;
  }
  // Spread examples across IDs within each topic so we see more than the first import.
  const groups = [...topics].sort((a, b) => b[1].unmatched - a[1].unmatched);
  const breakdown = groups.map(([topic, { scanned, skipped, forReview, unmatched }]) =>
    ({ topic, scanned, skipped, forReview, unmatched }));
  const sample = groups.flatMap(([, { examples }]) => scienceSample(examples, 5)).slice(0, 100);
  const summary = { scanned, skipped, forReview: rows.length, unmatched: scanned - skipped - rows.length };
  const definitions = rows.filter(r => r.kind === 'Definition').length;
  const counts = { ...summary, references: rows.length - definitions, definitions };
  save({
    review: followUp ? 'Additional element matches only. Review each question and answer. Sample rows are unverified examples.'
      : 'All rows are unverified. Check each full clue and option. Dictionary matches can omit clues. The unmatched sample is for planning only.',
    source: followUp ? 'scripts/factcheck/science-facts.tsv' : source, license, ...counts, breakdown, rows, sample,
  });
  console.table(breakdown);
  console.table([counts]);
}

main().catch(err => {
  console.error(err.message, err.cause?.message ?? '');
  process.exitCode = 1;
});
