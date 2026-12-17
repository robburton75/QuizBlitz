/** Preview unless explicitly committed. The decisions output is never an input. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { reviewedScience } from './science-decisions';
import { reviewedPilot } from './science-pilot';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: {
    commit: { type: 'boolean' }, 'follow-up': { type: 'boolean' }, pilot: { type: 'boolean' },
  } });
  if (values.pilot) {
    if (values['follow-up']) throw new Error('Choose one Science batch at a time.');
    const input = 'science-pilot.json';
    const rows = reviewedPilot(fs.readFileSync('out/factcheck/' + input, 'utf8'));
    const selected = rows.filter(r => r.recommendation === 'Approve');
    const hold = rows.length - selected.length;
    const file = 'out/factcheck/science-pilot-decisions.json';
    fs.writeFileSync(file, JSON.stringify({
      input, review: 'Questions and answers only. Check any generated options separately.',
      approve: selected.length, hold, rows,
    }, null, 2) + '\n');
    console.log('Science pilot recommendations only. See', file);
    await signOff('SCIENCE', 'Science review (Human Body pilot)', selected, hold, !!values.commit);
    return;
  }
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
