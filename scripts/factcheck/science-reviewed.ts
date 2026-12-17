/** Preview unless explicitly committed. The decisions output is never an input. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { reviewedScience } from './science-decisions';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { commit: { type: 'boolean' } } });
  const report = reviewedScience(fs.readFileSync('out/factcheck/science-review.json', 'utf8'));
  const selected = report.rows.filter(r => r.recommendation === 'Approve').map(r => {
    const links = [r.url];
    if (r.sense) links.push('(WordNet 3.0 noun ' + r.sense + ')');
    if (r.contextUrl) links.push(r.contextUrl);
    return { ...r, links };
  });
  const excluded = report.rows.length - selected.length;
  const file = 'out/factcheck/science-decisions.json';
  fs.writeFileSync(file, JSON.stringify({
    review: 'AI-assisted recommendations only. Check generated options separately. Dictionary extracts are clues and may be incomplete or dated.',
    approve: selected.length, hold: excluded, ...report,
  }, null, 2) + '\n');
  console.log('Science recommendations only. See', file);
  await signOff('SCIENCE', 'Science review', selected, excluded, !!values.commit);
}

main().catch(err => {
  console.error(err.message);
  process.exitCode = 1;
});
