/** Operator sign-off for one Songs & Artists export. Preview by default. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { musicContext, musicHolds, reviewedMusic } from './music-decisions';
import { signOff } from './sign-off';

async function main() {
  const { values } = parseArgs({ options: { commit: { type: 'boolean' } } });
  const rows = reviewedMusic(fs.readFileSync('out/factcheck/music-review.json', 'utf8'));
  const held = musicHolds();
  const decisions = rows.map((row, i) => ({
    ...row,
    ...musicContext(i + 1),
    recommendation: held.has(i + 1) ? 'Hold' : 'Approve',
    reason: held.get(i + 1),
  }));
  const file = 'out/factcheck/music-decisions.json';
  fs.writeFileSync(file, JSON.stringify(decisions, null, 2) + '\n');
  console.log('Songs & Artists recommendations only. See', file);
  const selected = decisions.filter((r) => r.recommendation === 'Approve').map((r) => ({
    ...r, links: [...new Set([...r.sources.map((s) => s.url), ...r.supportingUrls])],
  }));
  await signOff('MUSIC', 'Songs & Artists review', selected, held.size, !!values.commit);
}

main().catch((err) => {
  console.error(err.message);
  process.exitCode = 1;
});
