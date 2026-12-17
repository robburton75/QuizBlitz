/** Preview unless explicitly committed. The decisions output is never an input. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { reviewedScience } from './science-decisions';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { commit: { type: 'boolean' }, 'follow-up': { type: 'boolean' } } });
  const followUp = !!values['follow-up'];
  const input = followUp ? 'science-follow-up.json' : 'science-review.json';
  const report = reviewedScience(fs.readFileSync('out/factcheck/' + input, 'utf8'), followUp);
  const selected = report.rows.filter(r => r.recommendation === 'Approve').map(r => {
    const links = [r.url];
    if (r.sense) links.push('(WordNet 3.0 noun ' + r.sense + ')');
    if (r.contextUrl) links.push(r.contextUrl);
    return { ...r, links };
  });
  const excluded = report.rows.length - selected.length;
  const file = 'out/factcheck/' + (followUp ? 'science-follow-up-decisions.json' : 'science-decisions.json');
  fs.writeFileSync(file, JSON.stringify({
    input,
    review: followUp ? 'Element names and symbols checked against PubChem. No wrong options were supplied. Check generated alternatives separately.'
      : 'AI-assisted recommendations only. Check generated options separately. Dictionary extracts are clues and may be incomplete or dated.',
    approve: selected.length, hold: excluded, ...report,
  }, null, 2) + '\n');
  console.log('Science recommendations only. See', file);
  await signOff('SCIENCE', followUp ? 'Science review (element symbols)' : 'Science review', selected, excluded, !!values.commit);
}

main().catch(err => {
  console.error(err.message);
  process.exitCode = 1;
});
