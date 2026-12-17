/** Review only the original Geography batch. Recompute all decisions before a commit. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { reviewedGeography } from './geography-decisions';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { commit: { type: 'boolean' } } });
  const rows = reviewedGeography(fs.readFileSync('out/factcheck/geography-review.json', 'utf8'));
  const selected = rows.filter(r => r.recommendation === 'Approve').map(r => ({ ...r, links: [r.url] }));
  const excluded = rows.length - selected.length;
  const file = 'out/factcheck/geography-decisions.json';
  fs.writeFileSync(file, JSON.stringify({
    review: 'AI-assisted review of questions and answers only. No wrong options were supplied. Check generated alternatives separately.',
    approve: selected.length, hold: excluded, rows,
  }, null, 2) + '\n');
  console.log('Geography recommendations only. See', file);
  await signOff('GEOGRAPHY', 'Geography review', selected, excluded, !!values.commit);
}

main().catch(err => {
  console.error(err.message);
  process.exitCode = 1;
});
