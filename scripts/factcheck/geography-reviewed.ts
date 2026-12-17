/** Preview one Geography batch by default. Recompute all decisions before a commit. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { reviewedGeography } from './geography-decisions';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { commit: { type: 'boolean' }, 'follow-up': { type: 'boolean' } } });
  const followUp = !!values['follow-up'];
  const input = followUp ? 'geography-follow-up.json' : 'geography-review.json';
  const rows = reviewedGeography(fs.readFileSync('out/factcheck/' + input, 'utf8'), followUp);
  const selected = rows.filter(r => r.recommendation === 'Approve').map(r => ({ ...r, links: [r.url] }));
  const excluded = rows.length - selected.length;
  const file = 'out/factcheck/' + (followUp ? 'geography-follow-up-decisions.json' : 'geography-decisions.json');
  fs.writeFileSync(file, JSON.stringify({
    review: 'AI-assisted review of questions and answers only. No wrong options were supplied. Check generated alternatives separately.',
    input,
    convention: followUp ? 'Seven continents. Central America is part of North America.' : undefined,
    approve: selected.length, hold: excluded, rows,
  }, null, 2) + '\n');
  console.log('Geography recommendations only. See', file);
  const label = followUp ? 'Geography follow-up (seven continents)' : 'Geography review';
  await signOff('GEOGRAPHY', label, selected, excluded, !!values.commit);
}

main().catch(err => {
  console.error(err.message);
  process.exitCode = 1;
});
