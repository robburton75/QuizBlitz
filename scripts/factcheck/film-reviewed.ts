/** Optional operator sign-off on the first reviewed Film report. Preview unless --commit is supplied. */
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { connect, readSettings } from '../db/lib/db';
import { loadFactCheckConfig } from './config';
import { loadQuestionsById } from './db';
import { FactChecker } from './engine';
import { firstFilmReview } from './film-search';

// One-based positions in the fingerprinted report, never question IDs.
const held = new Map([
  [29, 'Remove the disputed filming first.'],
  [45, 'Add 1968 to distinguish the sequel.'],
  [47, 'Add 1977 or the rescue of Penny.'],
  [75, 'Add 1995 to distinguish the sequel.'],
  [79, 'The film uses John for the historical Joseph Merrick.'],
  [97, 'Clarify that Alcatraz is the setting.'],
]);

async function main() {
  const { values } = parseArgs({ options: { commit: { type: 'boolean' } } });
  const rows = firstFilmReview(fs.readFileSync('out/factcheck/film-review.json', 'utf8'));
  const selected = rows.filter((_, i) => !held.has(i + 1));
  const ids = selected.map((r) => r.id);
  console.table([...held].map(([pos, reason]) => ({ id: rows[pos - 1].id, answer: rows[pos - 1].answer, reason })));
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
        const url = r.url.endsWith('/The_Favourite') ? 'https://www.searchlightpictures.com/thefavourite/' : r.url;
        const result = await tx.request()
          .input('QuestionId', sql.Int, r.id)
          .input('Decision', sql.VarChar(20), 'Correct')
          .input('Notes', sql.NVarChar(500), 'AI-assisted film review 1, operator approved. Question and answer only. ' + url)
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
