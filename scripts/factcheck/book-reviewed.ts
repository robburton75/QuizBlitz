/** Operator sign-off for the reviewed Books & Authors export. Preview by default. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { bookHolds, bookSources, reviewedBooks, extraBookSource } from './book-decisions';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { commit: { type: 'boolean' } } });
  const rows = reviewedBooks(fs.readFileSync('out/factcheck/book-review.json', 'utf8'));
  const held = bookHolds();
  const decisions = rows.map((row, i) => ({
    ...row,
    sources: bookSources(i + 1, row),
    supportingUrl: extraBookSource(i + 1, row),
    recommendation: held.has(i + 1) ? 'Hold' : 'Approve',
    reason: held.get(i + 1),
  }));
  const file = 'out/factcheck/book-decisions.json';
  fs.writeFileSync(file, JSON.stringify(decisions, null, 2) + '\n');
  console.log('Books & Authors recommendations only. See', file);
  const selected = decisions.filter((r) => r.recommendation === 'Approve').map((r) => {
    const links = r.sources.map((s) => s.url);
    if (r.supportingUrl) links.push(r.supportingUrl);
    return { ...r, links };
  });
  await signOff('LITERATURE', 'Books & Authors review', selected, held.size, !!values.commit);
}

main().catch((err) => {
  console.error(err.message);
  process.exitCode = 1;
});
