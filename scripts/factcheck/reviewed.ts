/** One reviewed batch. The report and question IDs stay on the operator's machine. */
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import { parseArgs } from 'node:util';
import { connect, readSettings, type Pool, type Sql } from '../db/lib/db';
import { parseCsv } from '../db/lib/parsers';
import { loadFactCheckConfig } from './config';
import { loadQuestionsById, recordChecks, type RecordedCheck } from './db';
import { FactChecker } from './engine';

const preview = 'out/factcheck/unsupported-preview.csv';
const sample = 'out/factcheck/topic-sample.json';
const reviewedHash = '15f38254af09210dab8ac03cf959b0ee3101095acdbc952831a541b4c100faeb';

function readReviewed() {
  const [header, ...rows] = parseCsv(fs.readFileSync(preview, 'utf8').replace(/^\uFEFF/, ''), ',');
  if (header?.cells.slice(0, 7).join(',') !== 'id,status,question,answer,source_says,source,checker')
    throw new Error('Expected the original unsupported preview report.');
  // Exclude the periodic table questions with options in their wording.
  const approved = rows.filter(({ cells }) => cells[1] === 'Verified' && cells[6] !== 'reference:groups')
    .map(({ cells }) => [Number(cells[0]), cells[2], cells[3], cells[6]] as const)
    .sort((a, b) => a[0] - b[0]);
  const digest = createHash('sha256').update(JSON.stringify(approved)).digest('hex');
  if (approved.length !== 181 || digest !== reviewedHash)
    throw new Error('This report does not match the reviewed 181. Use the original CSV or run --sample-only.');
  return approved;
}

async function release(sql: Sql, pool: Pool, commit: boolean) {
  const approved = readReviewed();
  const ids = approved.map(([id]) => id);
  const checker = new FactChecker({ ...loadFactCheckConfig(), offline: true });
  const tx = pool.transaction();
  await tx.begin(sql.ISOLATION_LEVEL.SERIALIZABLE);
  try {
    const states = await tx.request().input('ids', sql.NVarChar(sql.MAX), JSON.stringify(ids))
      .query<{ QuestionId: number; UseStatus: string; Verification: string }>(`
        SELECT q.QuestionId, r.UseStatus, r.Verification
        FROM content.Question AS q WITH (UPDLOCK)
        JOIN content.vQuestionReadiness AS r ON r.QuestionId = q.QuestionId
        WHERE q.QuestionId IN (SELECT CAST([value] AS int) FROM OPENJSON(@ids))`);
    const byId = new Map(states.recordset.map((r) => [r.QuestionId, r]));
    const questions = await loadQuestionsById(sql, tx, ids);
    const pending: RecordedCheck[] = [];
    for (const [id, question, answer, rule] of approved) {
      const q = questions.get(id);
      const state = byId.get(id);
      if (!q || q.question !== question || q.answer !== answer)
        throw new Error(`Question #${id} is missing or has changed since review.`);
      if (state?.UseStatus === 'Ready' && state.Verification === 'Verified') continue;
      if (state?.UseStatus !== 'Held' || state.Verification !== 'Unsupported')
        throw new Error(`Question #${id} is no longer held as Unsupported.`);
      const outcome = await checker.check(q, true);
      if (outcome.status !== 'Verified' || outcome.checker !== rule)
        throw new Error(`Question #${id} failed its local reference check.`);
      pending.push({ questionId: id, answer, outcome });
    }
    if (commit && pending.length) {
      const saved = await recordChecks(sql, tx, pending, 'bank');
      for (const { questionId } of pending) {
        const row = saved.get(questionId);
        if (!row?.applied || row.status !== 'Verified') throw new Error(`Verification failed for #${questionId}.`);
      }
      await tx.commit();
    } else {
      await tx.rollback();
    }
    console.log(`${commit ? 'Newly verified' : 'Would verify'}: ${pending.length}. Already ready: ${approved.length - pending.length}.`);
  } catch (err) {
    await tx.rollback().catch(() => {}); // SQL Server may already have rolled back.
    throw err;
  }
}

async function sampleTopics(pool: Pool) {
  const result = await pool.request().query<{ id: number; category: string; topic: string; question: string; answer: string }>(`
    WITH ranked AS (
      SELECT q.QuestionId, category = c.Name, topic = sc.Name,
             rn = ROW_NUMBER() OVER (PARTITION BY c.Code ORDER BY
               HASHBYTES('SHA2_256', CONCAT(N'QuizBlitz-topic-1/', q.QuestionId)), q.QuestionId)
      FROM content.Question AS q
      JOIN content.vQuestionReadiness AS r ON r.QuestionId = q.QuestionId
      JOIN ref.Category AS c ON c.CategoryId = q.CategoryId
      JOIN ref.SubCategory AS sc ON sc.SubCategoryId = q.SubCategoryId
      WHERE r.UseStatus = 'Held' AND r.Verification = 'Unsupported'
        AND ((c.Code = 'LITERATURE' AND sc.Name = N'Books & Authors')
          OR (c.Code = 'MUSIC' AND sc.Name = N'Songs & Artists')
          OR (c.Code = 'FILM' AND sc.Name = N'Films')
          OR (c.Code = 'TELEVISION' AND sc.Name = N'TV Shows & Series'))
    )
    SELECT id = t.QuestionId, t.category, t.topic, question = q.QuestionText, answer = a.AnswerText
    FROM ranked AS t
    JOIN content.Question AS q ON q.QuestionId = t.QuestionId
    JOIN content.vQuestionAnswer AS a ON a.QuestionId = t.QuestionId
    WHERE t.rn <= 25 ORDER BY t.category, t.rn`);
  const rows = result.recordset;
  fs.mkdirSync('out/factcheck', { recursive: true });
  fs.writeFileSync(sample, JSON.stringify(rows, null, 2) + '\n');
  for (const topic of new Set(rows.map((r) => r.topic)))
    console.log(`${topic}: ${rows.filter((r) => r.topic === topic).length}`);
  console.log(`Sampled ${rows.length} held questions into ${sample}. Their status is unchanged.`);
  if (rows.length < 100) console.warn('Fewer than 25 eligible questions found in at least one topic.');
}

async function main() {
  const { values } = parseArgs({ options: { commit: { type: 'boolean' }, 'sample-only': { type: 'boolean' } } });
  if (values.commit && values['sample-only']) throw new Error('Choose --commit or --sample-only.');
  const settings = readSettings();
  console.log('Using', settings.server, settings.database);
  const { sql, pool } = await connect(settings);
  try {
    if (!values['sample-only']) await release(sql, pool, !!values.commit);
    await sampleTopics(pool);
  } finally {
    await pool.close();
  }
}

main().catch((err) => {
  console.error(err.message);
  process.exitCode = 1;
});
