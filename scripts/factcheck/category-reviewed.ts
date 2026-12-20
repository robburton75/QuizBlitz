/** The local decisions report is for inspection only. Preview unless explicitly committed. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { reviewedCategories, reviewFor } from './category-decisions';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { category: { type: 'string' }, batch: { type: 'string' }, commit: { type: 'boolean' } } });
  const review = reviewFor(values.category?.trim().toUpperCase() ?? '');
  if (!review) throw new Error('Choose a reviewed category with --category from ' + reviewedCategories.join(', ') + '.');
  const batch = Number(values.batch ?? '1');
  if (!Number.isInteger(batch) || batch < 1 || batch > review.count)
    throw new Error('Choose a reviewed ' + review.label + ' batch from 1 to ' + review.count + '.');
  const name = 'out/factcheck/' + review.name(batch);
  const input = name + '.json';
  const rows = review.reviewed(fs.readFileSync(input, 'utf8'), batch);
  const selected = rows.filter(r => r.recommendation === 'Approve');
  const hold = rows.length - selected.length;
  const file = name + '-decisions.json';
  fs.writeFileSync(file, JSON.stringify({
    input, review: 'AI-assisted recommendations for questions and answers only. Check generated options separately.',
    approve: selected.length, hold, rows,
  }, null, 2) + '\n');
  console.log(review.label + ' recommendations only. See', file);
  await signOff(review.category, review.label + ' review ' + batch, selected, hold, !!values.commit);
}

main().catch(err => {
  console.error(err.message);
  process.exitCode = 1;
});
