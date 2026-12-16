/** Reading questions for a fact check and saving the results. */
import type { Pool, Sql } from '../db/lib/db';
import type { CheckOutcome } from './engine';
import type { CheckInput } from './types';

export interface BankQuestion extends CheckInput {
  id: number;
  videoId?: string;
  importSourceUrl?: string;
  status: string | null;
  checkedAt: Date | null;
  manualVerifiedUntil: Date | null;
  isTimeSensitive: boolean | null;
}

// Keep the optional YouTube schema out of queries against the rest of the bank.
// CROSS APPLY preserves the original batch filter and returns at most one reference per question.
const selectQuestions = (top = '', youtube = false) => `
SELECT ${top}q.QuestionId, q.QuestionText, Answer = qa.AnswerText,
       ${youtube ? 'refrow.VideoId, refrow.EvidenceUrl,' : ''}
       WrongOptions = (SELECT N'[' + STRING_AGG(N'"' + STRING_ESCAPE(a.AnswerText, 'json') + N'"', N',') + N']'
                       FROM content.QuestionOption AS qo JOIN content.Answer AS a ON a.AnswerId = qo.AnswerId
                       WHERE qo.QuestionId = q.QuestionId AND qo.IsCorrect = 0),
       Category = c.Name, SubCategory = sc.Name, Status = fs.Code, q.FactCheckedAt, q.ManualVerifiedUntil,
       q.IsTimeSensitive, q.TimeSensitiveOverride
FROM content.Question AS q
JOIN ref.QuestionStatus AS s ON s.QuestionStatusId = q.QuestionStatusId
JOIN ref.Category AS c ON c.CategoryId = q.CategoryId
JOIN content.vQuestionAnswer AS qa ON qa.QuestionId = q.QuestionId
LEFT JOIN ref.SubCategory AS sc ON sc.SubCategoryId = q.SubCategoryId
LEFT JOIN ref.FactCheckStatus AS fs ON fs.FactCheckStatusId = q.FactCheckStatusId
${youtube ? `CROSS APPLY (
  SELECT TOP (1) y.VideoId, y.EvidenceUrl FROM youtube.QuestionSource AS y
  WHERE y.ExportId = @youtubeBatch AND y.QuestionId = q.QuestionId AND y.ImportId = q.SourceBatchId
  ORDER BY y.RowNumber
) AS refrow` : ''}`;

interface Row {
  QuestionId: number;
  VideoId?: string;
  EvidenceUrl?: string | null;
  QuestionText: string;
  Answer: string;
  WrongOptions: string | null;
  Category: string;
  SubCategory: string | null;
  Status: string | null;
  FactCheckedAt: Date | null;
  ManualVerifiedUntil: Date | null;
  IsTimeSensitive: boolean | null;
  TimeSensitiveOverride: boolean | null;
}

const toQuestion = (r: Row): BankQuestion => ({
  id: r.QuestionId,
  videoId: r.VideoId,
  importSourceUrl: r.EvidenceUrl ?? undefined,
  question: r.QuestionText,
  answer: r.Answer,
  wrongOptions: r.WrongOptions ? (JSON.parse(r.WrongOptions) as string[]) : [],
  category: r.Category,
  subCategory: r.SubCategory ?? undefined,
  timeSensitiveOverride: r.TimeSensitiveOverride,
  status: r.Status,
  checkedAt: r.FactCheckedAt,
  manualVerifiedUntil: r.ManualVerifiedUntil,
  isTimeSensitive: r.IsTimeSensitive,
});

export type Selection = 'due' | 'unchecked' | 'failed' | 'unsupported' | 'all';

/**
 * Questions to check (Active and PendingReview only).
 *   due        never checked, source was down, older than staleDays, or time-sensitive and older than timeSensitiveDays
 *   unsupported  only active rows with a saved Unsupported result, in ID order
 *   unchecked  never checked
 *   failed     Disputed, Unconfirmed, NotFound or SourceError
 *   all        everything
 */
export const loadBankQuestions = async (
  sql: Sql,
  pool: Pool,
  opts: { selection: Selection; afterId?: number; youtubeBatch?: string; categories?: string[]; ids?: number[]; staleDays: number; timeSensitiveDays: number; limit?: number },
): Promise<BankQuestion[]> => {
  const where: string[] = [`s.Code IN ('Active', 'PendingReview')`];
  // Apply this filter even if an explicit ID list is supplied.
  const scan = opts.selection === 'unsupported';
  if (scan) where.push("s.Code = 'Active' AND s.IsSelectable = 1 AND fs.Code = 'Unsupported' AND q.QuestionId > @afterId");
  if (opts.ids?.length) where.push(`q.QuestionId IN (SELECT CAST([value] AS int) FROM OPENJSON(@ids))`);
  if (opts.categories?.length) where.push(`(c.Code IN (SELECT [value] FROM OPENJSON(@cats)) OR c.Name IN (SELECT [value] FROM OPENJSON(@cats)))`);
  if (!opts.ids?.length) {
    if (opts.selection === 'unchecked') where.push('q.FactCheckStatusId IS NULL');
    if (opts.selection === 'failed') where.push(`fs.Code IN ('Disputed', 'Unconfirmed', 'NotFound', 'SourceError')`);
    if (opts.selection === 'due')
      where.push(`(q.FactCheckStatusId IS NULL OR fs.Code = 'SourceError'
                   OR (q.FactCheckSource = N'Manual review' AND q.ManualVerifiedUntil <= SYSUTCDATETIME())
                   OR q.FactCheckedAt < DATEADD(day, -@stale, SYSUTCDATETIME())
                   OR (COALESCE(q.TimeSensitiveOverride, q.IsTimeSensitive, 0) = 1
                       AND q.FactCheckedAt < DATEADD(day, -@tsDays, SYSUTCDATETIME())))`);
  }
  const top = opts.limit ? `TOP (${Math.floor(opts.limit)}) ` : '';
  const res = await pool
    .request()
    .input('ids', sql.NVarChar(sql.MAX), JSON.stringify(opts.ids ?? []))
    .input('afterId', sql.Int, opts.afterId ?? 0)
    .input('youtubeBatch', sql.UniqueIdentifier, opts.youtubeBatch ?? null)
    .input('cats', sql.NVarChar(sql.MAX), JSON.stringify(opts.categories ?? []))
    .input('stale', sql.Int, opts.staleDays)
    .input('tsDays', sql.Int, opts.timeSensitiveDays)
    .query<Row>(`${selectQuestions(top, opts.youtubeBatch !== undefined)} WHERE ${where.join(' AND ')}
                 ORDER BY ${scan ? 'q.QuestionId' : 'CASE WHEN q.FactCheckStatusId IS NULL THEN 0 ELSE 1 END, q.FactCheckedAt, q.QuestionId'}`);
  return res.recordset.map(toQuestion);
};

/** Questions with these ids, any status. */
export const loadQuestionsById = async (sql: Sql, pool: Pick<Pool, 'request'>, ids: number[]): Promise<Map<number, BankQuestion>> => {
  const res = await pool
    .request()
    .input('ids', sql.NVarChar(sql.MAX), JSON.stringify(ids))
    .query<Row>(`${selectQuestions()} WHERE q.QuestionId IN (SELECT CAST([value] AS int) FROM OPENJSON(@ids))`);
  return new Map(res.recordset.map((r) => [r.QuestionId, toQuestion(r)]));
};

export interface RecordedCheck {
  questionId: number;
  outcome: CheckOutcome;
  answer: string;
  videoId?: number;
  /** Status to store when it differs from outcome.status (a build-time option conflict is not the question's fault). */
  status?: CheckOutcome['status'];
}

/** Saves results through content.usp_RecordFactChecks, in batches. Returns the status each question has now. */
export const recordChecks = async (sql: Sql, pool: Pick<Pool, 'request'>, checks: RecordedCheck[], context: 'bank' | 'build') => {
  const current = new Map<number, { status: string; applied: boolean }>();
  for (let i = 0; i < checks.length; i += 200) {
    const batch = checks.slice(i, i + 200).map((c) => ({
      questionId: c.questionId,
      status: c.status ?? c.outcome.status,
      checker: c.outcome.checker,
      source: c.outcome.source,
      sourceUrl: c.outcome.sourceUrl,
      sourceSays: c.outcome.sourceSays,
      detail: c.outcome.detail,
      timeSensitive: c.outcome.timeSensitive,
      answer: c.answer,
      videoId: c.videoId,
    }));
    const res = await pool
      .request()
      .input('Checks', sql.NVarChar(sql.MAX), JSON.stringify(batch))
      .input('Context', sql.VarChar(10), context)
      .execute<{ QuestionId: number; CurrentStatus: string | null; Applied: boolean }>('content.usp_RecordFactChecks');
    for (const r of res.recordset) current.set(r.QuestionId, { status: r.CurrentStatus ?? '', applied: r.Applied });
  }
  return current;
};
