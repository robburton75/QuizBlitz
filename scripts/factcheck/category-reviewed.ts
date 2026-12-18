/** The local decisions report is for inspection only. Preview unless explicitly committed. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { mythologyName, reviewedMythology, reviewedMythologyCount } from './category-decisions';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { category: { type: 'string' }, batch: { type: 'string' }, commit: { type: 'boolean' } } });
  if (values.category?.trim().toUpperCase() !== 'MYTHOLOGY')
    throw new Error('Only --category MYTHOLOGY has decisions for this command.');
  const batch = Number(values.batch ?? '1');
  if (!Number.isInteger(batch) || batch < 1 || batch > reviewedMythologyCount)
    throw new Error('Choose a reviewed Mythology batch from 1 to ' + reviewedMythologyCount + '.');
  const name = 'out/factcheck/' + mythologyName(batch);
  const input = name + '.json';
  const rows = reviewedMythology(fs.readFileSync(input, 'utf8'), batch);
  const selected = rows.filter(r => r.recommendation === 'Approve');
  const hold = rows.length - selected.length;
  const file = name + '-decisions.json';
  fs.writeFileSync(file, JSON.stringify({
    input, review: 'AI-assisted recommendations for questions and answers only. Check generated options separately.',
    approve: selected.length, hold, rows,
  }, null, 2) + '\n');
  console.log('Mythology recommendations only. See', file);
  await signOff('MYTHOLOGY', 'Mythology review ' + batch, selected, hold, !!values.commit);
}

main().catch(err => {
  console.error(err.message);
  process.exitCode = 1;
});
