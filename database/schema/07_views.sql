/*
    QuizBlitz question database - 07 Views and usage functions

    Usage is measured against a video's "usage date": the date it was first published if it has been,
    otherwise the date it is scheduled for. Cancelled videos do not count.
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO


CREATE OR ALTER VIEW video.vVideoUsage
AS
SELECT
    v.VideoId,
    v.OutputName,
    v.CategoryId,
    v.VideoStatusId,
    UsageDate = COALESCE(p.FirstPublishedOn, v.ScheduledFor)
FROM video.Video AS v
JOIN ref.VideoStatus AS s ON s.VideoStatusId = v.VideoStatusId
OUTER APPLY (SELECT FirstPublishedOn = CAST(MIN(pb.PublishedAt) AS date)
             FROM video.Publication AS pb WHERE pb.VideoId = v.VideoId) AS p
WHERE s.HoldsContent = 1;
GO

/* Correct answer of every question (one row per question). */
CREATE OR ALTER VIEW content.vQuestionAnswer
AS
SELECT qo.QuestionId, a.AnswerId, a.AnswerText, a.NormalisedText AS NormalisedAnswer
FROM content.QuestionOption AS qo
JOIN content.Answer AS a ON a.AnswerId = qo.AnswerId
WHERE qo.IsCorrect = 1;
GO

/* Usage history per question (videos that are planned, rendered, published or failed-and-awaiting-rerender). */
CREATE OR ALTER VIEW content.vQuestionUsage
AS
SELECT
    q.QuestionId,
    TimesUsed   = COUNT(u.VideoId),
    FirstUsedOn = MIN(u.UsageDate),
    LastUsedOn  = MAX(CASE WHEN u.UsageDate <= CAST(SYSUTCDATETIME() AS date) THEN u.UsageDate END),
    NextUsedOn  = MIN(CASE WHEN u.UsageDate >  CAST(SYSUTCDATETIME() AS date) THEN u.UsageDate END)
FROM content.Question AS q
LEFT JOIN video.VideoQuestion AS vq ON vq.QuestionId = q.QuestionId
LEFT JOIN video.vVideoUsage AS u ON u.VideoId = vq.VideoId
GROUP BY q.QuestionId;
GO

/* One readable row per question. */
CREATE OR ALTER VIEW content.vQuestionDetail
AS
SELECT
    q.QuestionId,
    Category      = c.Name,
    SubCategory   = sc.Name,
    Difficulty    = d.Name,
    Status        = s.Code,
    q.IsTrap,
    q.QuestionText,
    CorrectAnswer = qa.AnswerText,
    Options       = (SELECT STRING_AGG(a.AnswerText, N' | ') WITHIN GROUP (ORDER BY qo.SortOrder)
                     FROM content.QuestionOption AS qo JOIN content.Answer AS a ON a.AnswerId = qo.AnswerId
                     WHERE qo.QuestionId = q.QuestionId),
    q.Explanation,
    FunFacts      = (SELECT COUNT(*) FROM content.FunFact AS f WHERE f.QuestionId = q.QuestionId AND f.IsActive = 1),
    FactCheck     = fcs.Code,
    q.FactCheckedAt,
    q.FactCheckSource,
    IsTimeSensitive = COALESCE(q.TimeSensitiveOverride, q.IsTimeSensitive),
    u.TimesUsed,
    u.LastUsedOn,
    u.NextUsedOn,
    SourceFile    = sf.FileName,
    q.SourceRowNumber,
    q.SourceRef,
    q.CreatedAt
FROM content.Question AS q
JOIN ref.Category AS c ON c.CategoryId = q.CategoryId
JOIN ref.Difficulty AS d ON d.DifficultyId = q.DifficultyId
JOIN ref.QuestionStatus AS s ON s.QuestionStatusId = q.QuestionStatusId
LEFT JOIN ref.SubCategory AS sc ON sc.SubCategoryId = q.SubCategoryId
LEFT JOIN ref.FactCheckStatus AS fcs ON fcs.FactCheckStatusId = q.FactCheckStatusId
LEFT JOIN content.vQuestionAnswer AS qa ON qa.QuestionId = q.QuestionId
LEFT JOIN content.vQuestionUsage AS u ON u.QuestionId = q.QuestionId
LEFT JOIN ingest.Batch AS b ON b.BatchId = q.SourceBatchId
LEFT JOIN ingest.SourceFile AS sf ON sf.SourceFileId = b.SourceFileId;
GO

/* Possible duplicates waiting for a decision (resolve with content.usp_ResolveSimilarity). */
CREATE OR ALTER VIEW content.vReviewQueue
AS
SELECT
    qs.QuestionId,
    NewQuestion       = nq.QuestionText,
    NewAnswer         = na.AnswerText,
    qs.SimilarQuestionId,
    ExistingQuestion  = eq.QuestionText,
    ExistingAnswer    = ea.AnswerText,
    ExistingStatus    = es.Code,
    qs.Score,
    qs.MatchReason,
    SourceFile        = sf.FileName,
    nq.SourceRowNumber,
    qs.DetectedAt
FROM content.QuestionSimilarity AS qs
JOIN ref.SimilarityStatus AS ss ON ss.SimilarityStatusId = qs.SimilarityStatusId AND ss.Code = 'Pending'
JOIN content.Question AS nq ON nq.QuestionId = qs.QuestionId
JOIN content.Question AS eq ON eq.QuestionId = qs.SimilarQuestionId
JOIN ref.QuestionStatus AS es ON es.QuestionStatusId = eq.QuestionStatusId
LEFT JOIN content.vQuestionAnswer AS na ON na.QuestionId = nq.QuestionId
LEFT JOIN content.vQuestionAnswer AS ea ON ea.QuestionId = eq.QuestionId
LEFT JOIN ingest.Batch AS b ON b.BatchId = nq.SourceBatchId
LEFT JOIN ingest.SourceFile AS sf ON sf.SourceFileId = b.SourceFileId;
GO

/* Pairs that must share a cooldown (both directions). */
CREATE OR ALTER VIEW content.vRelatedQuestion
AS
SELECT qs.QuestionId, RelatedQuestionId = qs.SimilarQuestionId
FROM content.QuestionSimilarity AS qs
JOIN ref.SimilarityStatus AS ss ON ss.SimilarityStatusId = qs.SimilarityStatusId AND ss.Code = 'Related'
UNION ALL
SELECT qs.SimilarQuestionId, qs.QuestionId
FROM content.QuestionSimilarity AS qs
JOIN ref.SimilarityStatus AS ss ON ss.SimilarityStatusId = qs.SimilarityStatusId AND ss.Code = 'Related';
GO

/* A question can stay in the bank for later review without being usable.
   Keep the original fact-check history and the duplicate-review workflow independent. */
CREATE OR ALTER VIEW content.vQuestionReadiness
AS
SELECT r.QuestionId, r.CategoryId, r.QuestionStatus, r.Verification,
       UseStatus = CASE WHEN r.QuestionStatus <> 'Active' OR r.IsSelectable = 0 THEN 'Inactive'
                        WHEN r.Verification = 'Verified' THEN 'Ready' ELSE 'Held' END
FROM (
    SELECT q.QuestionId, q.CategoryId, QuestionStatus = s.Code, s.IsSelectable,
           Verification = CASE WHEN fs.Code = 'Verified' AND q.FactCheckSource = N'Manual review'
                                 AND (q.ManualVerifiedUntil IS NULL OR q.ManualVerifiedUntil <= SYSUTCDATETIME())
                               THEN 'Expired' ELSE COALESCE(fs.Code, 'Unchecked') END
    FROM content.Question AS q
    JOIN ref.QuestionStatus AS s ON s.QuestionStatusId = q.QuestionStatusId
    LEFT JOIN ref.FactCheckStatus AS fs ON fs.FactCheckStatusId = q.FactCheckStatusId
) AS r;
GO

/*
    Questions of a category that may go into a video scheduled for @ForDate:
      - status is selectable (Active)
      - neither the question nor a Related question is used within the QUESTION cooldown of @ForDate
      - its correct answer is not the correct answer of a question used within the CORRECT_ANSWER cooldown
      - it has not reached the QUESTION MaxUses cap
      - its answer has a current verification
    Cooldowns look both backwards and forwards, because videos are often planned ahead.
*/
CREATE OR ALTER FUNCTION content.fn_AvailableQuestions (@ForDate date, @CategoryId int)
RETURNS TABLE
AS
RETURN
    SELECT
        q.QuestionId,
        q.DifficultyId,
        qa.NormalisedAnswer,
        u.TimesUsed,
        LastUsedOn = (SELECT MAX(vu.UsageDate) FROM video.VideoQuestion AS vq JOIN video.vVideoUsage AS vu ON vu.VideoId = vq.VideoId
                      WHERE vq.QuestionId = q.QuestionId AND vu.UsageDate <= @ForDate)
    FROM content.Question AS q
    JOIN content.vQuestionReadiness AS ready ON ready.QuestionId = q.QuestionId AND ready.UseStatus = 'Ready'
    JOIN content.vQuestionAnswer AS qa ON qa.QuestionId = q.QuestionId
    CROSS APPLY (SELECT TimesUsed = COUNT(*) FROM video.VideoQuestion AS vq JOIN video.vVideoUsage AS vu ON vu.VideoId = vq.VideoId
                 WHERE vq.QuestionId = q.QuestionId) AS u
    OUTER APPLY ref.fn_CooldownRule('QUESTION', q.CategoryId) AS qr
    OUTER APPLY ref.fn_CooldownRule('CORRECT_ANSWER', q.CategoryId) AS ar
    WHERE q.CategoryId = @CategoryId
      AND (qr.MaxUses IS NULL OR u.TimesUsed < qr.MaxUses)
      -- the question itself, or a question marked Related to it, used too close to @ForDate
      AND NOT EXISTS (
            SELECT 1
            FROM video.VideoQuestion AS vq
            JOIN video.vVideoUsage AS vu ON vu.VideoId = vq.VideoId
            WHERE ABS(DATEDIFF(day, vu.UsageDate, @ForDate)) < ISNULL(qr.CooldownDays, 0)
              AND (vq.QuestionId = q.QuestionId
                   OR vq.QuestionId IN (SELECT r.RelatedQuestionId FROM content.vRelatedQuestion AS r WHERE r.QuestionId = q.QuestionId)))
      -- the same correct answer used too close to @ForDate (any category)
      AND NOT EXISTS (
            SELECT 1
            FROM video.VideoQuestion AS vq
            JOIN video.vVideoUsage AS vu ON vu.VideoId = vq.VideoId
            JOIN content.vQuestionAnswer AS va ON va.QuestionId = vq.QuestionId
            WHERE va.NormalisedAnswer = qa.NormalisedAnswer
              AND ABS(DATEDIFF(day, vu.UsageDate, @ForDate)) < ISNULL(ar.CooldownDays, 0));
GO

/* Stock check: how many questions each category/difficulty has, and how many could be used today. */
CREATE OR ALTER VIEW content.vQuestionStock
AS
SELECT
    Category       = c.Name,
    Difficulty     = d.Name,
    Active         = SUM(CASE WHEN s.Code = 'Active' THEN 1 ELSE 0 END),
    PendingReview  = SUM(CASE WHEN s.Code = 'PendingReview' THEN 1 ELSE 0 END),
    NeverUsed      = SUM(CASE WHEN s.Code = 'Active' AND ISNULL(u.TimesUsed, 0) = 0 THEN 1 ELSE 0 END),
    AvailableToday = SUM(CASE WHEN av.QuestionId IS NOT NULL THEN 1 ELSE 0 END)
FROM content.Question AS q
JOIN ref.Category AS c ON c.CategoryId = q.CategoryId
JOIN ref.Difficulty AS d ON d.DifficultyId = q.DifficultyId
JOIN ref.QuestionStatus AS s ON s.QuestionStatusId = q.QuestionStatusId
LEFT JOIN content.vQuestionUsage AS u ON u.QuestionId = q.QuestionId
OUTER APPLY (SELECT a.QuestionId FROM content.fn_AvailableQuestions(CAST(SYSUTCDATETIME() AS date), q.CategoryId) AS a
             WHERE a.QuestionId = q.QuestionId) AS av
GROUP BY c.Name, d.Name, d.SortOrder;
GO

/* Videos with their copy, status and question list. */
CREATE OR ALTER VIEW video.vVideoSummary
AS
SELECT
    v.VideoId,
    v.OutputName,
    v.ScheduledFor,
    Status     = s.Code,
    Category   = c.Name,
    Difficulty = d.Name,
    Theme      = t.Code,
    v.QuestionCount,
    Hook       = (SELECT ec.CopyText FROM video.VideoCopy AS vc JOIN content.EngagementCopy AS ec ON ec.EngagementCopyId = vc.EngagementCopyId
                  JOIN ref.CopyType AS ct ON ct.CopyTypeId = vc.CopyTypeId WHERE vc.VideoId = v.VideoId AND ct.Code = 'HOOK'),
    QuestionIds = (SELECT STRING_AGG(CAST(vq.QuestionId AS varchar(12)), ',') WITHIN GROUP (ORDER BY vq.Position)
                   FROM video.VideoQuestion AS vq WHERE vq.VideoId = v.VideoId),
    Platforms   = (SELECT STRING_AGG(p.Name, ', ') FROM video.Publication AS pb JOIN ref.Platform AS p ON p.PlatformId = pb.PlatformId
                   WHERE pb.VideoId = v.VideoId),
    v.CreatedAt,
    v.RenderedAt,
    v.OutputPath
FROM video.Video AS v
JOIN ref.VideoStatus AS s ON s.VideoStatusId = v.VideoStatusId
JOIN ref.Category AS c ON c.CategoryId = v.CategoryId
JOIN ref.Difficulty AS d ON d.DifficultyId = v.DifficultyId
JOIN ref.Theme AS t ON t.ThemeId = v.ThemeId;
GO

/* Import history. */
CREATE OR ALTER VIEW ingest.vBatchSummary
AS
SELECT
    b.BatchId,
    sf.FileName,
    Status = bs.Code,
    b.ParserName,
    b.StartedAt,
    b.CompletedAt,
    b.RunBy,
    b.RowsRead,
    b.RowsInserted,
    b.RowsForReview,
    b.RowsDuplicate,
    b.RowsInvalid,
    b.ErrorMessage
FROM ingest.Batch AS b
JOIN ingest.SourceFile AS sf ON sf.SourceFileId = b.SourceFileId
JOIN ref.BatchStatus AS bs ON bs.BatchStatusId = b.BatchStatusId;
GO
