/*
    QuizBlitz question database - 08 Ingestion and review procedures

    ingest.usp_IngestFile           Imports one parsed file (as JSON) with validation and duplicate detection.
    content.usp_ResolveSimilarity   Records the review decision for a possible duplicate.
    content.usp_SetQuestionStatus   Retires / re-activates a question by hand.

    The .txt parser (scripts/db/ingest.ts) turns a file into this JSON array and calls usp_IngestFile:
    [
      { "row": 1, "line": 12, "category": "Geography", "difficulty": "Hard",
        "question": "What is the capital of Australia?", "options": ["Sydney", "Canberra", "Melbourne"],
        "correctAnswer": "Canberra", "explanation": "...", "funFact": "..." }
    ]
    "line", "category", "difficulty" and "funFact" are optional; @DefaultCategory / @DefaultDifficulty fill gaps.
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO


CREATE OR ALTER PROCEDURE ingest.usp_IngestFile
    @FileName           nvarchar(260),
    @FileHash           binary(32),
    @QuestionsJson      nvarchar(max),
    @ParserName         varchar(50)    = 'json',
    @ParserVersion      varchar(20)    = '1',
    @FilePath           nvarchar(1000) = NULL,
    @FileSizeBytes      bigint         = NULL,
    @DefaultCategory    nvarchar(100)  = NULL,
    @DefaultDifficulty  nvarchar(50)   = NULL,
    @Force              bit            = 0,   -- import again even though this exact file was imported before
    @DryRun             bit            = 0,   -- do everything, report, then roll back
    @BatchId            int            = NULL OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @Summary TABLE (BatchId int, FileName nvarchar(260), Status varchar(20), RowsRead int, RowsInserted int,
                            RowsForReview int, RowsDuplicate int, RowsInvalid int, DryRun bit, Message nvarchar(1000));
    DECLARE @Rows TABLE (RowNumber int, SourceLine int, Outcome varchar(30), QuestionText nvarchar(500),
                         QuestionId int, MatchedQuestionId int, MatchedQuestionText nvarchar(500), MatchScore decimal(5,4), Message nvarchar(1000));

    /* An unchanged file that has already been imported is skipped unless @Force = 1. */
    DECLARE @PreviousBatchId int =
        (SELECT TOP (1) b.BatchId
         FROM ingest.Batch AS b
         JOIN ingest.SourceFile AS sf ON sf.SourceFileId = b.SourceFileId
         JOIN ref.BatchStatus AS bs ON bs.BatchStatusId = b.BatchStatusId
         WHERE sf.FileHash = @FileHash AND bs.Code = 'Completed'
         ORDER BY b.BatchId DESC);

    IF @PreviousBatchId IS NOT NULL AND @Force = 0
    BEGIN
        SET @BatchId = @PreviousBatchId;
        SELECT BatchId = @PreviousBatchId, FileName = @FileName, Status = 'AlreadyImported', RowsRead = 0, RowsInserted = 0,
               RowsForReview = 0, RowsDuplicate = 0, RowsInvalid = 0, DryRun = @DryRun,
               Message = CONCAT(N'This exact file was already imported in batch ', @PreviousBatchId, N'. Use @Force = 1 to import it again.');
        SELECT * FROM @Rows;
        RETURN 0;
    END;

    IF ISJSON(@QuestionsJson) = 0
        THROW 50001, N'@QuestionsJson is not valid JSON.', 1;

    DECLARE @StatusCompleted tinyint = (SELECT BatchStatusId FROM ref.BatchStatus WHERE Code = 'Completed'),
            @StatusRunning   tinyint = (SELECT BatchStatusId FROM ref.BatchStatus WHERE Code = 'Running'),
            @StatusFailed    tinyint = (SELECT BatchStatusId FROM ref.BatchStatus WHERE Code = 'Failed'),
            @OutInserted     tinyint = (SELECT IngestOutcomeId FROM ref.IngestOutcome WHERE Code = 'Inserted'),
            @OutForReview    tinyint = (SELECT IngestOutcomeId FROM ref.IngestOutcome WHERE Code = 'InsertedForReview'),
            @OutExactDup     tinyint = (SELECT IngestOutcomeId FROM ref.IngestOutcome WHERE Code = 'ExactDuplicate'),
            @OutFileDup      tinyint = (SELECT IngestOutcomeId FROM ref.IngestOutcome WHERE Code = 'DuplicateInFile'),
            @OutInvalid      tinyint = (SELECT IngestOutcomeId FROM ref.IngestOutcome WHERE Code = 'Invalid'),
            @QActive         tinyint = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'Active'),
            @QPending        tinyint = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'PendingReview'),
            @QRejected       tinyint = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'Rejected'),
            @SimPending      tinyint = (SELECT SimilarityStatusId FROM ref.SimilarityStatus WHERE Code = 'Pending'),
            @NearThreshold   decimal(18,4) = ref.fn_SettingDecimal('NearDuplicateThreshold', 0.70),
            @SameAnsThreshold decimal(18,4) = ref.fn_SettingDecimal('SameAnswerThreshold', 0.40),
            @MinShared       int = CAST(ref.fn_SettingDecimal('MinSharedTokens', 2) AS int);

    BEGIN TRY
        BEGIN TRANSACTION;

        /* One import at a time, so two files cannot both insert the same new question. */
        EXEC sp_getapplock @Resource = N'QuizBlitz.Ingest', @LockMode = 'Exclusive', @LockOwner = 'Transaction', @LockTimeout = 60000;

        /* ---- 1. Source file and batch ------------------------------------------------------------ */
        DECLARE @SourceFileId int = (SELECT SourceFileId FROM ingest.SourceFile WHERE FileHash = @FileHash);
        IF @SourceFileId IS NULL
        BEGIN
            INSERT ingest.SourceFile (FileName, FilePath, FileHash, FileSizeBytes) VALUES (@FileName, @FilePath, @FileHash, @FileSizeBytes);
            SET @SourceFileId = SCOPE_IDENTITY();
        END;

        INSERT ingest.Batch (SourceFileId, BatchStatusId, ParserName, ParserVersion)
        VALUES (@SourceFileId, @StatusRunning, @ParserName, @ParserVersion);
        SET @BatchId = SCOPE_IDENTITY();

        /* ---- 2. Shred the JSON into staging (raw values kept, over-long text flagged) ------------- */
        CREATE TABLE #Raw
        (
            RowNumber int, SourceLine int, Category nvarchar(max), Difficulty nvarchar(max), Question nvarchar(max),
            CorrectAnswer nvarchar(max), Explanation nvarchar(max), FunFact nvarchar(max), Options nvarchar(max), TooLong nvarchar(200)
        );
        INSERT #Raw (RowNumber, SourceLine, Category, Difficulty, Question, CorrectAnswer, Explanation, FunFact, Options)
        SELECT COALESCE(j.[row], CAST(r.[key] AS int) + 1), j.line,
               NULLIF(LTRIM(RTRIM(COALESCE(j.category, @DefaultCategory))), N''),
               NULLIF(LTRIM(RTRIM(COALESCE(j.difficulty, @DefaultDifficulty))), N''),
               NULLIF(LTRIM(RTRIM(j.question)), N''), NULLIF(LTRIM(RTRIM(j.correctAnswer)), N''),
               NULLIF(LTRIM(RTRIM(j.explanation)), N''), NULLIF(LTRIM(RTRIM(j.funFact)), N''), j.options
        FROM OPENJSON(@QuestionsJson) AS r
        CROSS APPLY OPENJSON(r.[value]) WITH (
            [row] int '$.row', line int '$.line', category nvarchar(max) '$.category', difficulty nvarchar(max) '$.difficulty',
            question nvarchar(max) '$.question', options nvarchar(max) '$.options' AS JSON, correctAnswer nvarchar(max) '$.correctAnswer',
            explanation nvarchar(max) '$.explanation', funFact nvarchar(max) '$.funFact') AS j;

        UPDATE #Raw SET TooLong = NULLIF(CONCAT(
              CASE WHEN LEN(Question) > 500 THEN N'question > 500 characters; ' END,
              CASE WHEN LEN(Explanation) > 1000 THEN N'explanation > 1000 characters; ' END,
              CASE WHEN LEN(FunFact) > 500 THEN N'fun fact > 500 characters; ' END,
              CASE WHEN LEN(CorrectAnswer) > 200 THEN N'answer > 200 characters; ' END,
              CASE WHEN LEN(Category) > 100 OR LEN(Difficulty) > 50 THEN N'category/difficulty too long; ' END), N'');

        INSERT ingest.StagingQuestion (BatchId, RowNumber, SourceLine, CategoryText, DifficultyText, QuestionText,
                                       CorrectAnswerText, Explanation, FunFact, Message)
        SELECT @BatchId, RowNumber, SourceLine, LEFT(Category, 100), LEFT(Difficulty, 50), LEFT(Question, 500),
               LEFT(CorrectAnswer, 200), LEFT(Explanation, 1000), LEFT(FunFact, 500), TooLong
        FROM #Raw;

        INSERT ingest.StagingOption (StagingQuestionId, OptionNumber, OptionText, NormalisedText)
        SELECT sq.StagingQuestionId, CAST(o.[key] AS int) + 1, LEFT(LTRIM(RTRIM(o.[value])), 200),
               LEFT(content.fn_NormaliseAnswer(LTRIM(RTRIM(o.[value]))), 200)
        FROM #Raw AS r
        JOIN ingest.StagingQuestion AS sq ON sq.BatchId = @BatchId AND sq.RowNumber = r.RowNumber
        CROSS APPLY OPENJSON(r.Options) AS o
        WHERE ISJSON(r.Options) = 1 AND CAST(o.[key] AS int) < 10;

        UPDATE sq SET Message = CONCAT(sq.Message, N'option longer than 200 characters; ')
        FROM ingest.StagingQuestion AS sq
        WHERE sq.BatchId = @BatchId
          AND EXISTS (SELECT 1 FROM #Raw AS r CROSS APPLY OPENJSON(r.Options) AS o
                      WHERE r.RowNumber = sq.RowNumber AND ISJSON(r.Options) = 1 AND LEN(o.[value]) > 200);

        /* ---- 3. Resolve and normalise ------------------------------------------------------------- */
        UPDATE sq SET
            CategoryId = COALESCE(
                (SELECT c.CategoryId FROM ref.Category AS c WHERE c.Code = sq.CategoryText OR c.Name = sq.CategoryText),
                (SELECT a.CategoryId FROM ref.CategoryAlias AS a WHERE a.Alias = sq.CategoryText)),
            DifficultyId = (SELECT d.DifficultyId FROM ref.Difficulty AS d WHERE d.Code = sq.DifficultyText OR d.Name = sq.DifficultyText),
            NormalisedQuestion = LEFT(content.fn_NormaliseText(sq.QuestionText), 500),
            NormalisedAnswer   = LEFT(content.fn_NormaliseAnswer(sq.CorrectAnswerText), 200)
        FROM ingest.StagingQuestion AS sq
        WHERE sq.BatchId = @BatchId;

        UPDATE ingest.StagingQuestion
        SET DedupHash = CAST(HASHBYTES('SHA2_256', CONCAT(NormalisedQuestion, N'|', NormalisedAnswer)) AS binary(32))
        WHERE BatchId = @BatchId AND NormalisedQuestion <> N'' AND NormalisedAnswer <> N'';

        /* ---- 4. Validate -------------------------------------------------------------------------- */
        UPDATE sq SET Message = NULLIF(CONCAT(sq.Message,
              CASE WHEN sq.QuestionText IS NULL OR sq.NormalisedQuestion = N'' THEN N'question is missing; ' END,
              CASE WHEN sq.CorrectAnswerText IS NULL THEN N'correct answer is missing; ' END,
              CASE WHEN sq.Explanation IS NULL THEN N'explanation is missing; ' END,
              CASE WHEN sq.CategoryText IS NULL THEN N'category is missing; '
                   WHEN sq.CategoryId IS NULL THEN CONCAT(N'unknown category "', sq.CategoryText, N'"; ') END,
              CASE WHEN sq.DifficultyText IS NULL THEN N'difficulty is missing; '
                   WHEN sq.DifficultyId IS NULL THEN CONCAT(N'unknown difficulty "', sq.DifficultyText, N'"; ') END,
              CASE WHEN o.OptionCount NOT BETWEEN 2 AND 4 THEN CONCAT(N'has ', o.OptionCount, N' options (2-4 allowed); ') END,
              CASE WHEN o.EmptyCount > 0 THEN N'an option is empty; ' END,
              CASE WHEN o.DistinctCount < o.OptionCount - o.EmptyCount THEN N'two options are the same; ' END,
              CASE WHEN sq.CorrectAnswerText IS NOT NULL AND o.CorrectCount = 0 THEN CONCAT(N'correct answer "', sq.CorrectAnswerText, N'" is not one of the options; ')
                   WHEN o.CorrectCount > 1 THEN N'correct answer matches more than one option; ' END), N'')
        FROM ingest.StagingQuestion AS sq
        CROSS APPLY (SELECT OptionCount   = COUNT(*),
                            EmptyCount    = SUM(CASE WHEN ISNULL(so.NormalisedText, N'') = N'' THEN 1 ELSE 0 END),
                            DistinctCount = COUNT(DISTINCT NULLIF(so.NormalisedText, N'')),
                            CorrectCount  = SUM(m.IsMatch)
                     FROM ingest.StagingOption AS so
                     CROSS APPLY (SELECT IsMatch = CASE WHEN so.NormalisedText = sq.NormalisedAnswer THEN 1 ELSE 0 END) AS m
                     WHERE so.StagingQuestionId = sq.StagingQuestionId) AS o
        WHERE sq.BatchId = @BatchId;

        UPDATE ingest.StagingQuestion SET IngestOutcomeId = @OutInvalid
        WHERE BatchId = @BatchId AND Message IS NOT NULL;

        /* ---- 5. Exact duplicates: earlier in the same file, then already in the bank ------------- */
        WITH d AS (
            SELECT sq.StagingQuestionId, sq.Message, sq.IngestOutcomeId,
                   FirstRow = FIRST_VALUE(sq.RowNumber) OVER (PARTITION BY sq.DedupHash ORDER BY sq.RowNumber),
                   rn = ROW_NUMBER() OVER (PARTITION BY sq.DedupHash ORDER BY sq.RowNumber)
            FROM ingest.StagingQuestion AS sq
            WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId IS NULL)
        UPDATE d SET IngestOutcomeId = @OutFileDup, Message = CONCAT(N'same question and answer as row ', FirstRow, N' of this file')
        WHERE rn > 1;

        UPDATE sq SET IngestOutcomeId = @OutExactDup, MatchedQuestionId = q.QuestionId, MatchScore = 1,
               Message = CONCAT(N'already in the bank as question ', q.QuestionId,
                                CASE WHEN q.QuestionStatusId = @QRejected THEN N' (previously rejected)' END)
        FROM ingest.StagingQuestion AS sq
        JOIN content.Question AS q ON q.DedupHash = sq.DedupHash
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId IS NULL;

        /* ---- 6. Insert new answers, questions, options, fun facts and tokens ---------------------- */
        INSERT content.Answer (AnswerText, NormalisedText)
        SELECT DISTINCT so.OptionText COLLATE Latin1_General_100_CS_AS, so.NormalisedText
        FROM ingest.StagingOption AS so
        JOIN ingest.StagingQuestion AS sq ON sq.StagingQuestionId = so.StagingQuestionId
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId IS NULL
          AND NOT EXISTS (SELECT 1 FROM content.Answer AS a WHERE a.AnswerText = so.OptionText COLLATE Latin1_General_100_CS_AS);

        /* Identity values follow the ORDER BY, so earlier rows of the file get lower QuestionIds. */
        INSERT content.Question (CategoryId, DifficultyId, QuestionStatusId, QuestionText, Explanation, NormalisedText,
                                 DedupHash, SourceBatchId, SourceRowNumber)
        SELECT sq.CategoryId, sq.DifficultyId, @QActive, sq.QuestionText, sq.Explanation, sq.NormalisedQuestion,
               sq.DedupHash, @BatchId, sq.RowNumber
        FROM ingest.StagingQuestion AS sq
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId IS NULL
        ORDER BY sq.RowNumber;

        UPDATE sq SET QuestionId = q.QuestionId, IngestOutcomeId = @OutInserted
        FROM ingest.StagingQuestion AS sq
        JOIN content.Question AS q ON q.DedupHash = sq.DedupHash AND q.SourceBatchId = @BatchId
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId IS NULL;

        INSERT content.QuestionOption (QuestionId, AnswerId, IsCorrect, SortOrder)
        SELECT sq.QuestionId, a.AnswerId,
               CASE WHEN so.NormalisedText = sq.NormalisedAnswer THEN 1 ELSE 0 END,
               so.OptionNumber
        FROM ingest.StagingQuestion AS sq
        JOIN ingest.StagingOption AS so ON so.StagingQuestionId = sq.StagingQuestionId
        JOIN content.Answer AS a ON a.AnswerText = so.OptionText COLLATE Latin1_General_100_CS_AS
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId = @OutInserted;

        INSERT content.FunFact (QuestionId, FactText)
        SELECT sq.QuestionId, sq.FunFact
        FROM ingest.StagingQuestion AS sq
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId = @OutInserted AND sq.FunFact IS NOT NULL;

        INSERT content.QuestionToken (QuestionId, Token)
        SELECT sq.QuestionId, t.Token
        FROM ingest.StagingQuestion AS sq
        CROSS APPLY content.fn_Tokens(sq.NormalisedQuestion) AS t
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId = @OutInserted;

        /* ---- 7. Near-duplicates: compare each new question with every older, non-rejected one ----- */
        CREATE TABLE #Similar (QuestionId int, SimilarQuestionId int, Score decimal(5,4), MatchReason varchar(30));

        -- Same question wording, different correct answer (possible conflict, or a "which of these" question)
        INSERT #Similar (QuestionId, SimilarQuestionId, Score, MatchReason)
        SELECT n.QuestionId, o.QuestionId, 1, 'SameQuestionDifferentAnswer'
        FROM content.Question AS n
        JOIN content.Question AS o ON o.QuestionHash = n.QuestionHash AND o.QuestionId < n.QuestionId AND o.QuestionStatusId <> @QRejected
        WHERE n.SourceBatchId = @BatchId;

        -- Word overlap (Jaccard similarity of significant words)
        WITH NewTokens AS (
            SELECT t.QuestionId, t.Token FROM content.QuestionToken AS t
            JOIN content.Question AS q ON q.QuestionId = t.QuestionId WHERE q.SourceBatchId = @BatchId),
        Shared AS (
            SELECT nt.QuestionId, SimilarQuestionId = ot.QuestionId, SharedCount = COUNT(*)
            FROM NewTokens AS nt
            JOIN content.QuestionToken AS ot ON ot.Token = nt.Token AND ot.QuestionId < nt.QuestionId
            GROUP BY nt.QuestionId, ot.QuestionId
            HAVING COUNT(*) >= @MinShared),
        Counts AS (
            SELECT QuestionId, TokenCount = COUNT(*) FROM content.QuestionToken GROUP BY QuestionId),
        Scored AS (
            SELECT s.QuestionId, s.SimilarQuestionId,
                   Score = CAST(1.0 * s.SharedCount / (cn.TokenCount + co.TokenCount - s.SharedCount) AS decimal(5,4)),
                   SameAnswer = CASE WHEN na.NormalisedAnswer = oa.NormalisedAnswer THEN 1 ELSE 0 END
            FROM Shared AS s
            JOIN Counts AS cn ON cn.QuestionId = s.QuestionId
            JOIN Counts AS co ON co.QuestionId = s.SimilarQuestionId
            JOIN content.Question AS oq ON oq.QuestionId = s.SimilarQuestionId AND oq.QuestionStatusId <> @QRejected
            JOIN content.vQuestionAnswer AS na ON na.QuestionId = s.QuestionId
            JOIN content.vQuestionAnswer AS oa ON oa.QuestionId = s.SimilarQuestionId)
        INSERT #Similar (QuestionId, SimilarQuestionId, Score, MatchReason)
        SELECT sc.QuestionId, sc.SimilarQuestionId, sc.Score,
               CASE WHEN sc.SameAnswer = 1 THEN 'SimilarWordingSameAnswer' ELSE 'SimilarWording' END
        FROM Scored AS sc
        WHERE (sc.Score >= @NearThreshold OR (sc.SameAnswer = 1 AND sc.Score >= @SameAnsThreshold))
          AND NOT EXISTS (SELECT 1 FROM #Similar AS x WHERE x.QuestionId = sc.QuestionId AND x.SimilarQuestionId = sc.SimilarQuestionId);

        INSERT content.QuestionSimilarity (QuestionId, SimilarQuestionId, Score, MatchReason, SimilarityStatusId, DetectedBatchId)
        SELECT QuestionId, SimilarQuestionId, Score, MatchReason, @SimPending, @BatchId FROM #Similar;

        UPDATE q SET QuestionStatusId = @QPending
        FROM content.Question AS q
        WHERE q.SourceBatchId = @BatchId AND EXISTS (SELECT 1 FROM #Similar AS s WHERE s.QuestionId = q.QuestionId);

        UPDATE sq SET IngestOutcomeId = @OutForReview, MatchedQuestionId = best.SimilarQuestionId, MatchScore = best.Score,
               Message = CONCAT(N'held for review: resembles question ', best.SimilarQuestionId, N' (', best.MatchReason, N', score ',
                                FORMAT(best.Score, 'N2'), N')', CASE WHEN best.Others > 0 THEN CONCAT(N' and ', best.Others, N' other(s)') END)
        FROM ingest.StagingQuestion AS sq
        CROSS APPLY (SELECT TOP (1) s.SimilarQuestionId, s.Score, s.MatchReason,
                            Others = COUNT(*) OVER () - 1
                     FROM #Similar AS s WHERE s.QuestionId = sq.QuestionId
                     ORDER BY s.Score DESC, s.SimilarQuestionId) AS best
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId = @OutInserted;

        /* ---- 8. Totals and report ------------------------------------------------------------------ */
        UPDATE b SET
            BatchStatusId = @StatusCompleted, CompletedAt = SYSUTCDATETIME(),
            RowsRead      = x.RowsRead,
            RowsInserted  = x.RowsInserted,
            RowsForReview = x.RowsForReview,
            RowsDuplicate = x.RowsDuplicate,
            RowsInvalid   = x.RowsInvalid
        FROM ingest.Batch AS b
        CROSS APPLY (SELECT RowsRead      = COUNT(*),
                            RowsInserted  = SUM(CASE WHEN IngestOutcomeId = @OutInserted THEN 1 ELSE 0 END),
                            RowsForReview = SUM(CASE WHEN IngestOutcomeId = @OutForReview THEN 1 ELSE 0 END),
                            RowsDuplicate = SUM(CASE WHEN IngestOutcomeId IN (@OutExactDup, @OutFileDup) THEN 1 ELSE 0 END),
                            RowsInvalid   = SUM(CASE WHEN IngestOutcomeId = @OutInvalid THEN 1 ELSE 0 END)
                     FROM ingest.StagingQuestion WHERE BatchId = @BatchId) AS x
        WHERE b.BatchId = @BatchId;

        INSERT @Summary
        SELECT b.BatchId, @FileName, CASE WHEN @DryRun = 1 THEN 'DryRun' ELSE 'Completed' END,
               b.RowsRead, b.RowsInserted, b.RowsForReview, b.RowsDuplicate, b.RowsInvalid, @DryRun,
               CASE WHEN @PreviousBatchId IS NOT NULL THEN CONCAT(N'Re-imported with @Force (previous batch ', @PreviousBatchId, N').') END
        FROM ingest.Batch AS b WHERE b.BatchId = @BatchId;

        INSERT @Rows
        SELECT sq.RowNumber, sq.SourceLine, o.Code, sq.QuestionText, sq.QuestionId, sq.MatchedQuestionId, mq.QuestionText,
               sq.MatchScore, sq.Message
        FROM ingest.StagingQuestion AS sq
        JOIN ref.IngestOutcome AS o ON o.IngestOutcomeId = sq.IngestOutcomeId
        LEFT JOIN content.Question AS mq ON mq.QuestionId = sq.MatchedQuestionId
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId <> @OutInserted;

        IF @DryRun = 1
        BEGIN
            ROLLBACK TRANSACTION;
            SET @BatchId = NULL;
        END
        ELSE
            COMMIT TRANSACTION;

        SELECT * FROM @Summary;
        SELECT * FROM @Rows ORDER BY RowNumber;
        RETURN 0;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;

        /* Leave a record of the failed attempt (outside the rolled-back transaction). */
        IF @DryRun = 0
        BEGIN
            DECLARE @Err nvarchar(4000) = ERROR_MESSAGE();
            DECLARE @FailedFileId int = (SELECT SourceFileId FROM ingest.SourceFile WHERE FileHash = @FileHash);
            IF @FailedFileId IS NULL
            BEGIN
                INSERT ingest.SourceFile (FileName, FilePath, FileHash, FileSizeBytes) VALUES (@FileName, @FilePath, @FileHash, @FileSizeBytes);
                SET @FailedFileId = SCOPE_IDENTITY();
            END;
            INSERT ingest.Batch (SourceFileId, BatchStatusId, ParserName, ParserVersion, CompletedAt, ErrorMessage)
            VALUES (@FailedFileId, @StatusFailed, @ParserName, @ParserVersion, SYSUTCDATETIME(), @Err);
            SET @BatchId = SCOPE_IDENTITY();
        END;
        THROW;
    END CATCH;
END;
GO

/*
    Review decision for a possible duplicate (see content.vReviewQueue).
      Duplicate - the newer question (@QuestionId) is rejected; its other open reviews are closed.
      Distinct  - both questions stay; they are unrelated.
      Related   - both questions stay, but share a cooldown so they never appear close together.
    When the last open review of a question is resolved without "Duplicate", the question becomes Active.
*/
CREATE OR ALTER PROCEDURE content.usp_ResolveSimilarity
    @QuestionId         int,
    @SimilarQuestionId  int,
    @Decision           varchar(20),
    @Notes              nvarchar(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @Decision NOT IN ('Duplicate', 'Distinct', 'Related')
        THROW 50010, N'@Decision must be Duplicate, Distinct or Related.', 1;

    DECLARE @StatusId tinyint = (SELECT SimilarityStatusId FROM ref.SimilarityStatus WHERE Code = @Decision),
            @Pending  tinyint = (SELECT SimilarityStatusId FROM ref.SimilarityStatus WHERE Code = 'Pending'),
            @Closed   tinyint = (SELECT SimilarityStatusId FROM ref.SimilarityStatus WHERE Code = 'Closed'),
            @QPending tinyint = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'PendingReview'),
            @QActive  tinyint = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'Active'),
            @QRejected tinyint = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'Rejected');

    BEGIN TRANSACTION;

    UPDATE content.QuestionSimilarity
    SET SimilarityStatusId = @StatusId, ReviewedAt = SYSUTCDATETIME(), ReviewedBy = SUSER_SNAME(), ReviewNotes = @Notes
    WHERE QuestionId = @QuestionId AND SimilarQuestionId = @SimilarQuestionId;

    IF @@ROWCOUNT = 0
    BEGIN
        ROLLBACK TRANSACTION;
        THROW 50011, N'No such pair. QuestionId is the newer question and SimilarQuestionId the older one (see content.vReviewQueue).', 1;
    END;

    IF @Decision = 'Duplicate'
    BEGIN
        IF EXISTS (SELECT 1 FROM video.VideoQuestion WHERE QuestionId = @QuestionId)
        BEGIN
            ROLLBACK TRANSACTION;
            THROW 50012, N'This question is already used in a video, so it cannot be rejected. Retire it with content.usp_SetQuestionStatus instead.', 1;
        END;

        UPDATE content.Question SET QuestionStatusId = @QRejected, UpdatedAt = SYSUTCDATETIME(),
               Notes = CONCAT(N'Duplicate of question ', @SimilarQuestionId)
        WHERE QuestionId = @QuestionId;

        UPDATE content.QuestionSimilarity
        SET SimilarityStatusId = @Closed, ReviewedAt = SYSUTCDATETIME(), ReviewedBy = SUSER_SNAME(),
            ReviewNotes = CONCAT(N'Closed: question ', @QuestionId, N' was rejected as a duplicate of ', @SimilarQuestionId)
        WHERE (QuestionId = @QuestionId OR SimilarQuestionId = @QuestionId) AND SimilarityStatusId = @Pending;
    END
    ELSE IF NOT EXISTS (SELECT 1 FROM content.QuestionSimilarity WHERE QuestionId = @QuestionId AND SimilarityStatusId = @Pending)
    BEGIN
        UPDATE content.Question SET QuestionStatusId = @QActive, UpdatedAt = SYSUTCDATETIME()
        WHERE QuestionId = @QuestionId AND QuestionStatusId = @QPending;
    END;

    COMMIT TRANSACTION;

    SELECT q.QuestionId, Status = s.Code, OpenReviews = (SELECT COUNT(*) FROM content.QuestionSimilarity AS x
                                                         WHERE x.QuestionId = q.QuestionId AND x.SimilarityStatusId = @Pending)
    FROM content.Question AS q JOIN ref.QuestionStatus AS s ON s.QuestionStatusId = q.QuestionStatusId
    WHERE q.QuestionId = @QuestionId;
END;
GO

/* Retire a question (never used again, history kept) or bring it back. */
CREATE OR ALTER PROCEDURE content.usp_SetQuestionStatus
    @QuestionId  int,
    @StatusCode  varchar(20),   -- Active or Retired
    @Notes       nvarchar(500) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    IF @StatusCode NOT IN ('Active', 'Retired')
        THROW 50020, N'@StatusCode must be Active or Retired. Use content.usp_ResolveSimilarity for review decisions.', 1;

    IF @StatusCode = 'Active' AND EXISTS (SELECT 1 FROM content.QuestionSimilarity AS qs JOIN ref.SimilarityStatus AS s
                                          ON s.SimilarityStatusId = qs.SimilarityStatusId AND s.Code = 'Pending'
                                          WHERE qs.QuestionId = @QuestionId)
        THROW 50021, N'This question has open duplicate reviews. Resolve them first (content.vReviewQueue).', 1;

    UPDATE content.Question
    SET QuestionStatusId = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = @StatusCode),
        UpdatedAt = SYSUTCDATETIME(), Notes = COALESCE(@Notes, Notes)
    WHERE QuestionId = @QuestionId;

    IF @@ROWCOUNT = 0 THROW 50022, N'Question not found.', 1;
END;
GO
