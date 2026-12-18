/** The local decisions report is for inspection only. Preview unless explicitly committed. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { mythologyFile, reviewedMythology } from './category-decisions';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { category: { type: 'string' }, commit: { type: 'boolean' } } });
  if (values.category?.trim().toUpperCase() !== 'MYTHOLOGY')
    throw new Error('Only --category MYTHOLOGY has decisions for this command.');
  const rows = reviewedMythology(fs.readFileSync(mythologyFile, 'utf8'));
  const selected = rows.filter(r => r.recommendation === 'Approve');
  const hold = rows.length - selected.length;
  const file = 'out/factcheck/category-mythology-decisions.json';
  fs.writeFileSync(file, JSON.stringify({
    input: mythologyFile, review: 'AI-assisted recommendations for questions and answers only. Check generated options separately.',
    approve: selected.length, hold, rows,
  }, null, 2) + '\n');
  console.log('Mythology recommendations only. See', file);
  await signOff('MYTHOLOGY', 'Mythology review 1', selected, hold, !!values.commit);
}

main().catch(err => {
  console.error(err.message);
  process.exitCode = 1;
});
