/** Preview by default. Each TV report has its own evidence and exclusions. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { reviewedTv, tvHolds, tvReferences } from './tv-decisions';
import { remainingTvReview, remainingTvHolds, remainingTvReferences } from './tv-remaining';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { commit: { type: 'boolean' }, remaining: { type: 'boolean' } } });
  const batch = values.remaining
    ? { input: 'tv-remaining', output: 'tv-remaining-decisions', read: remainingTvReview,
        holds: remainingTvHolds, references: remainingTvReferences, label: 'TV Shows & Series review (remaining)' }
    : { input: 'tv-review', output: 'tv-decisions', read: reviewedTv,
        holds: tvHolds, references: tvReferences, label: 'TV Shows & Series review' };
  const rows = batch.read(fs.readFileSync('out/factcheck/' + batch.input + '.json', 'utf8'));
  const held = batch.holds();
  const decisions = rows.map((row, i) => ({
    ...row,
    supportingUrls: batch.references(i + 1),
    recommendation: held.has(i + 1) ? 'Hold' : 'Approve',
    reason: held.get(i + 1),
  }));
  const file = 'out/factcheck/' + batch.output + '.json';
  fs.writeFileSync(file, JSON.stringify({
    credit: 'Programme data adapted from TVmaze (https://www.tvmaze.com/), CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Selected credits and plain text descriptions.',
    rows: decisions,
  }, null, 2) + '\n');
  console.log('TV Shows & Series recommendations only. See', file);
  const selected = decisions.filter((r) => r.recommendation === 'Approve').map((r) => ({
    ...r, links: [r.url, ...r.supportingUrls],
  }));
  await signOff('TELEVISION', batch.label, selected, held.size, !!values.commit);
}

main().catch((err) => {
  console.error(err.message);
  process.exitCode = 1;
});
