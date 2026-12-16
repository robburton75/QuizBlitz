/** Optional operator sign-off on a reviewed Film report. Preview unless --commit is supplied. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { connect, readSettings } from '../db/lib/db';
import { loadFactCheckConfig } from './config';
import { loadQuestionsById } from './db';
import { FactChecker } from './engine';
import { remainingFilmReview, remainingHolds, supportingLink } from './film-remaining';
import { firstFilmReview, sampleFilmReview } from './film-search';

// One-based positions in the fingerprinted report, never question IDs.
const firstHolds = new Map([
  [29, 'Remove the disputed filming first.'],
  [45, 'Add 1968 to distinguish the sequel.'],
  [47, 'Add 1977 or the rescue of Penny.'],
  [75, 'Add 1995 to distinguish the sequel.'],
  [79, 'The film uses John for the historical Joseph Merrick.'],
  [97, 'Clarify that Alcatraz is the setting.'],
]);

const sampleHolds = new Map([
  [3, 'Use eight contestants. The ages are unconfirmed.'],
  [6, 'Use sisters. The film gives different ages.'],
  [24, 'Check the rank or use just Washburn.'],
  [30, 'Clarify the elevated railway scene and joint directing credit.'],
  [53, 'Review the full release title and accepted short title.'],
  [66, 'Make clear which actor plays the landowner.'],
  [69, 'Confirm the exact circus act or use the character name.'],
  [70, 'Remove the unsupported claim about Annie Hall.'],
  [82, 'Specify their first feature in starring roles.'],
  [100, 'Separate inheriting the title from the later rescue.'],
]);

// Some catalogue links now lead to a disambiguation page.
const references = new Map([
  ['The_Man_in_the_Moon', 'https://en.wikipedia.org/wiki/The_Man_in_the_Moon_(1991_film)'],
  ['Sense_and_Sensibility_(film)', 'https://en.wikipedia.org/wiki/Sense_and_Sensibility_(1995_film)'],
  ['Anaconda_(film)', 'https://en.wikipedia.org/wiki/Anaconda_(1997_film)'],
  ['Just_Like_Heaven_(film)', 'https://en.wikipedia.org/wiki/Just_like_Heaven_(2005_film)'],
  ['The_Hand_That_Rocks_the_Cradle_(film)', 'https://en.wikipedia.org/wiki/The_Hand_That_Rocks_the_Cradle_(1992_film)'],
  ['Sayonara', 'https://en.wikipedia.org/wiki/Sayonara_(1957_film)'],
  ['Starman_(film)', 'https://en.wikipedia.org/wiki/Starman_(1984_film)'],
  ['Charly', 'https://en.wikipedia.org/wiki/Charly_(1968_film)'],
  ['The_Loved_One_(film)', 'https://en.wikipedia.org/wiki/The_Loved_One_(1965_film)'],
  ['Frida_(film)', 'https://en.wikipedia.org/wiki/Frida_(2002_film)'],
  ['Anchors_Aweigh_(film)', 'https://en.wikipedia.org/wiki/Anchors_Aweigh_(1945_film)'],
  ['One_Fine_Day_(film)', 'https://en.wikipedia.org/wiki/One_Fine_Day_(1996_film)'],
  ['The_Favourite', 'https://www.searchlightpictures.com/thefavourite/'],
  ['The_Kingdom', 'https://en.wikipedia.org/wiki/The_Kingdom_(2007_film)'],
  ['The_Cat_in_the_Hat_(film)', 'https://en.wikipedia.org/wiki/The_Cat_in_the_Hat_(2003_film)'],
]);

function reference(url: string) {
  return references.get(url.slice(url.lastIndexOf('/') + 1)) ?? url;
}

async function main() {
  const { values } = parseArgs({ options: {
    commit: { type: 'boolean' }, sample: { type: 'boolean' }, remaining: { type: 'boolean' },
  } });
  if (values.sample && values.remaining) throw new Error('Choose either --sample or --remaining.');
  const [name, read, held, batch] = values.remaining
    ? ['film-remaining', remainingFilmReview, remainingHolds(), '3 (remaining)'] as const
    : values.sample
      ? ['film-sample', sampleFilmReview, sampleHolds, '2 (random sample)'] as const
      : ['film-review', firstFilmReview, firstHolds, '1'] as const;
  const rows = read(fs.readFileSync(`out/factcheck/${name}.json`, 'utf8')).map((row, i) => ({
    ...row, url: reference(row.url), supportingUrl: values.remaining ? supportingLink(i + 1) : undefined,
  }));
  console.log('Film review', batch);
  const selected = rows.filter((_, i) => !held.has(i + 1));
  const ids = selected.map((r) => r.id);
  if (values.remaining) {
    const path = 'out/factcheck/film-decisions.json';
    const decisions = rows.map((row, i) => ({
      ...row, recommendation: held.has(i + 1) ? 'Hold' : 'Approve',
      reason: held.get(i + 1),
    }));
    fs.writeFileSync(path, JSON.stringify(decisions, null, 2) + '\n');
    console.log('Recommendations only. See', path);
  } else console.table([...held].map(([pos, reason]) => ({ id: rows[pos - 1].id, answer: rows[pos - 1].answer, reason })));
  const checker = new FactChecker({ ...loadFactCheckConfig(), offline: true });
  const settings = readSettings();
  console.log('Using', settings.server, settings.database);
  const { pool, sql } = await connect(settings);
  const tx = pool.transaction();
  try {
    await tx.begin(sql.ISOLATION_LEVEL.SERIALIZABLE);
    const states = await tx.request().input('ids', sql.NVarChar(sql.MAX), JSON.stringify(ids))
      .query<{ QuestionId: number; UseStatus: string; Verification: string }>(`
        SELECT q.QuestionId, r.UseStatus, r.Verification
        FROM content.Question AS q WITH (UPDLOCK)
        JOIN content.vQuestionReadiness AS r ON r.QuestionId = q.QuestionId
        JOIN ref.Category AS c ON c.CategoryId = q.CategoryId
        WHERE c.Code = 'FILM' AND q.QuestionId IN (SELECT CAST([value] AS int) FROM OPENJSON(@ids))`);
    const byId = new Map(states.recordset.map((r) => [r.QuestionId, r]));
    const questions = await loadQuestionsById(sql, tx, ids);
    const pending: typeof selected = [];
    for (const r of selected) {
      const q = questions.get(r.id);
      const state = byId.get(r.id);
      if (!state || !q || q.question !== r.question || q.answer !== r.answer ||
          JSON.stringify(q.wrongOptions) !== JSON.stringify(r.wrongOptions))
        throw new Error(`Film question #${r.id} is missing or has changed since review.`);
      if (state.UseStatus === 'Ready' && state.Verification === 'Verified') continue;
      const gate = await checker.check(q, true);
      if (state.UseStatus !== 'Held' || state.Verification !== 'Unsupported' ||
          gate.status !== 'Unsupported' || gate.timeSensitive)
        throw new Error(`Question #${r.id} is no longer eligible for this review.`);
      pending.push(r);
    }
    if (values.commit && pending.length) {
      for (const r of pending) {
        const sources = [r.url, r.supportingUrl].filter(Boolean).join(' ');
        const result = await tx.request()
          .input('QuestionId', sql.Int, r.id)
          .input('Decision', sql.VarChar(20), 'Correct')
          .input('Notes', sql.NVarChar(500), `AI-assisted film review ${batch}, operator approved. Question and answer only. ${sources}`)
          .execute<{ QuestionId: number; FactCheck: string; ManualVerifiedUntil: Date }>('content.usp_ResolveFactCheck');
        const saved = result.recordset[0];
        if (saved?.QuestionId !== r.id || saved.FactCheck !== 'Verified' || !saved.ManualVerifiedUntil)
          throw new Error(`Could not confirm approval for #${r.id}.`);
      }
      await tx.commit();
    } else await tx.rollback();
    console.log(`${values.commit ? 'Newly approved' : 'Preview only. Would approve'}: ${pending.length}. Already ready: ${ids.length - pending.length}. Excluded: ${held.size}.`);
  } catch (err) {
    await tx.rollback().catch(() => {}); // SQL Server may already have rolled back.
    throw err;
  } finally {
    await pool.close();
  }
}

main().catch((err) => {
  console.error(err.message);
  process.exitCode = 1;
});
