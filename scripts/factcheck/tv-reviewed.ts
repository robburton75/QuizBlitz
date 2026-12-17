/** Preview by default. Sign off only the original TV Shows & Series review. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { reviewedTv, tvHolds, tvReferences } from './tv-decisions';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { commit: { type: 'boolean' } } });
  const rows = reviewedTv(fs.readFileSync('out/factcheck/tv-review.json', 'utf8'));
  const held = tvHolds();
  const decisions = rows.map((row, i) => ({
    ...row,
    supportingUrls: tvReferences(i + 1),
    recommendation: held.has(i + 1) ? 'Hold' : 'Approve',
    reason: held.get(i + 1),
  }));
  const file = 'out/factcheck/tv-decisions.json';
  fs.writeFileSync(file, JSON.stringify({
    credit: 'Programme data adapted from TVmaze (https://www.tvmaze.com/), CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Selected credits and plain text descriptions.',
    rows: decisions,
  }, null, 2) + '\n');
  console.log('TV Shows & Series recommendations only. See', file);
  const selected = decisions.filter((r) => r.recommendation === 'Approve').map((r) => ({
    ...r, links: [r.url, ...r.supportingUrls],
  }));
  await signOff('TELEVISION', 'TV Shows & Series review', selected, held.size, !!values.commit);
}

main().catch((err) => {
  console.error(err.message);
  process.exitCode = 1;
});
