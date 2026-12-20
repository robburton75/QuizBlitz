/** Transaction shared by the fingerprint-checked reviews. */
import { connect, readSettings } from '../db/lib/db';
import type { ReviewedCategory } from './category-decisions';
import { loadFactCheckConfig } from './config';
import { loadQuestionsById } from './db';
import { FactChecker } from './engine';

interface ReviewedQuestion {
  id: number;
  question: string;
  answer: string;
  wrongOptions: string[];
  links: string[];
  topic?: string;
}

export async function signOff(
  category: 'FILM' | 'LITERATURE' | 'MUSIC' | 'TELEVISION' | 'GEOGRAPHY' | 'SCIENCE' | ReviewedCategory,
  review: string, selected: ReviewedQuestion[], excluded: number, commit: boolean,
) {
  // Category reviews carry the topic of each row. The older single-topic
  // reviews have a fixed topic, and film reviews cover the whole category.
  const fixedTopics: Partial<Record<typeof category, string>> = {
    LITERATURE: 'Books & Authors', MUSIC: 'Songs & Artists', TELEVISION: 'TV Shows & Series',
  };
  const ids = selected.map((r) => r.id);
  const checker = new FactChecker({ ...loadFactCheckConfig(), offline: true });
  const settings = readSettings();
  console.log('Using', settings.server, settings.database);
  const { pool, sql } = await connect(settings);
  const tx = pool.transaction();
  try {
    await tx.begin(sql.ISOLATION_LEVEL.SERIALIZABLE);
    const states = await tx.request()
      .input('category', sql.VarChar(20), category)
      .input('ids', sql.NVarChar(sql.MAX), JSON.stringify(ids))
      .query<{ QuestionId: number; UseStatus: string; Verification: string }>(`
        SELECT q.QuestionId, r.UseStatus, r.Verification
        FROM content.Question AS q WITH (UPDLOCK)
        JOIN content.vQuestionReadiness AS r ON r.QuestionId = q.QuestionId
        JOIN ref.Category AS c ON c.CategoryId = q.CategoryId
        WHERE c.Code = @category AND q.QuestionId IN (SELECT CAST([value] AS int) FROM OPENJSON(@ids))`);
    const byId = new Map(states.recordset.map((r) => [r.QuestionId, r]));
    const questions = await loadQuestionsById(sql, tx, ids);
    const pending: typeof selected = [];
    for (const r of selected) {
      const q = questions.get(r.id);
      const state = byId.get(r.id);
      const expectedTopic = category === 'FILM' ? undefined : fixedTopics[category] ?? r.topic;
      if (!state || !q || (expectedTopic && q.subCategory !== expectedTopic) ||
          q.question !== r.question || q.answer !== r.answer ||
          JSON.stringify(q.wrongOptions) !== JSON.stringify(r.wrongOptions))
        throw new Error(`Question #${r.id} is missing or has changed since review.`);
      if (state.UseStatus === 'Ready' && state.Verification === 'Verified') continue;
      const gate = await checker.check(q, true);
      if (state.UseStatus !== 'Held' || state.Verification !== 'Unsupported' ||
          gate.status !== 'Unsupported' || gate.timeSensitive || (category !== 'FILM' && q.isTimeSensitive))
        throw new Error(`Question #${r.id} is no longer eligible for this review.`);
      pending.push(r);
    }
    if (commit && pending.length) {
      for (const r of pending) {
        const notes = `AI-assisted ${review}, operator approved. Question and answer only. ${r.links.join(' ')}`;
        if (!r.links.length || notes.length > 500) throw new Error(`Check references for #${r.id}.`);
        const result = await tx.request()
          .input('QuestionId', sql.Int, r.id)
          .input('Decision', sql.VarChar(20), 'Correct')
          .input('Notes', sql.NVarChar(500), notes)
          .execute<{ QuestionId: number; FactCheck: string; ManualVerifiedUntil: Date }>('content.usp_ResolveFactCheck');
        const saved = result.recordset[0];
        if (saved?.QuestionId !== r.id || saved.FactCheck !== 'Verified' || !saved.ManualVerifiedUntil)
          throw new Error(`Could not confirm approval for #${r.id}.`);
      }
      await tx.commit();
    } else await tx.rollback();
    console.log(`${commit ? 'Newly approved' : 'Preview only. Would approve'}: ${pending.length}. Already ready: ${ids.length - pending.length}. Excluded: ${excluded}.`);
  } catch (err) {
    await tx.rollback().catch(() => {}); // SQL Server may already have rolled back.
    throw err;
  } finally {
    await pool.close();
  }
}
