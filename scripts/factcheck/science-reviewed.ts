/** Preview unless explicitly committed. The decisions output is never an input. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { reviewedScience } from './science-decisions';
import { reviewedBody, reviewedPilot } from './science-pilot';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: {
    commit: { type: 'boolean' }, 'follow-up': { type: 'boolean' }, pilot: { type: 'boolean' }, body: { type: 'boolean' },
  } });
  if ([values.pilot, values.body, values['follow-up']].filter(Boolean).length > 1)
    throw new Error('Choose one Science batch at a time.');
  if (values.pilot || values.body) {
    const batch = values.body ? 'science-body' : 'science-pilot';
    const input = batch + '.json';
    const read = values.body ? reviewedBody : reviewedPilot;
    const rows = read(fs.readFileSync('out/factcheck/' + input, 'utf8'));
    const selected = rows.filter(r => r.recommendation === 'Approve');
    const hold = rows.length - selected.length;
    const file = 'out/factcheck/' + batch + '-decisions.json';
    fs.writeFileSync(file, JSON.stringify({
      input, review: 'Questions and answers only. Check any generated options separately.',
      approve: selected.length, hold, rows,
    }, null, 2) + '\n');
    console.log('Science recommendations only. See', file);
    const label = values.body ? 'Science review (Human Body 1)' : 'Science review (Human Body pilot)';
    await signOff('SCIENCE', label, selected, hold, !!values.commit);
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
