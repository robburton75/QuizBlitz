/*
    QuizBlitz question database - 08 Ingestion and review procedures

    ingest.usp_IngestFile           Imports one parsed file (as JSON) with validation and duplicate detection.
    content.usp_ResolveSimilarity   Records the review decision for a possible duplicate.
    content.usp_SetQuestionStatus   Retires / re-activates a question by hand.

    The file parsers (scripts/db/lib/parsers.ts) turn a CSV / text / JSON file into this JSON array:
    [
      { "row": 1, "line": 2, "sourceRef": "17", "category": "Mythology", "subCategory": "Norse Mythology - Roles",
        "difficulty": "2", "questionType": "direct", "isTrap": true,
        "question": "Who is the god of thunder in Norse mythology?", "correctAnswer": "Thor",
        "options": ["Thor", "Odin", "Loki"], "explanation": "...", "funFact": "..." }
    ]
    Only "question" and "correctAnswer" are required. "options" may be left out (the correct answer becomes the only
    stored option, and wrong answers are picked per video). @DefaultCategory / @DefaultDifficulty fill gaps.
    Difficulty may be a code, a name or its number (1 Easy, 2 Medium, 3 Hard, 4 Expert).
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
    @CreateCategories   bit            = 0,   -- 1 = add unknown categories instead of rejecting their rows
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
            @OutNearDup      tinyint = (SELECT IngestOutcomeId FROM ref.IngestOutcome WHERE Code = 'NearDuplicate'),
            @QActive         tinyint = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'Active'),
            @QPending        tinyint = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'PendingReview'),
            @QRejected       tinyint = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'Rejected'),
            @SimPending      tinyint = (SELECT SimilarityStatusId FROM ref.SimilarityStatus WHERE Code = 'Pending'),
            @SimClosed       tinyint = (SELECT SimilarityStatusId FROM ref.SimilarityStatus WHERE Code = 'Closed'),
            @AutoResolve     bit = CASE WHEN ref.fn_SettingDecimal('AutoResolveSimilar', 1) = 0 THEN 0 ELSE 1 END,
            @NearThreshold   decimal(18,4) = ref.fn_SettingDecimal('NearDuplicateThreshold', 0.70),
            @SameAnsThreshold decimal(18,4) = ref.fn_SettingDecimal('SameAnswerThreshold', 0.60),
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

        CREATE TABLE #Reworded (QuestionId int PRIMARY KEY);

        /* ---- 2. Shred the JSON into staging (raw values kept, over-long text flagged) ------------- */
        CREATE TABLE #Raw
        (
            RowNumber int, SourceLine int, SourceRef nvarchar(max), Category nvarchar(max), SubCategory nvarchar(max),
            Difficulty nvarchar(max), QuestionType nvarchar(max), IsTrap bit, Question nvarchar(max),
            CorrectAnswer nvarchar(max), Explanation nvarchar(max), FunFact nvarchar(max), Options nvarchar(max), TooLong nvarchar(200)
        );
        INSERT #Raw (RowNumber, SourceLine, SourceRef, Category, SubCategory, Difficulty, QuestionType, IsTrap, Question,
                     CorrectAnswer, Explanation, FunFact, Options)
        SELECT COALESCE(j.[row], CAST(r.[key] AS int) + 1), j.line, NULLIF(LTRIM(RTRIM(j.sourceRef)), N''),
               NULLIF(LTRIM(RTRIM(COALESCE(NULLIF(j.category, N''), @DefaultCategory))), N''),
               NULLIF(LTRIM(RTRIM(j.subCategory)), N''),
               NULLIF(LTRIM(RTRIM(COALESCE(NULLIF(j.difficulty, N''), @DefaultDifficulty))), N''),
               NULLIF(LTRIM(RTRIM(j.questionType)), N''), j.isTrap,
               NULLIF(LTRIM(RTRIM(j.question)), N''), NULLIF(LTRIM(RTRIM(j.correctAnswer)), N''),
               NULLIF(LTRIM(RTRIM(j.explanation)), N''), NULLIF(LTRIM(RTRIM(j.funFact)), N''), j.options
        FROM OPENJSON(@QuestionsJson) AS r
        CROSS APPLY OPENJSON(r.[value]) WITH (
            [row] int '$.row', line int '$.line', sourceRef nvarchar(max) '$.sourceRef',
            category nvarchar(max) '$.category', subCategory nvarchar(max) '$.subCategory',
            difficulty nvarchar(max) '$.difficulty', questionType nvarchar(max) '$.questionType', isTrap bit '$.isTrap',
            question nvarchar(max) '$.question', options nvarchar(max) '$.options' AS JSON, correctAnswer nvarchar(max) '$.correctAnswer',
            explanation nvarchar(max) '$.explanation', funFact nvarchar(max) '$.funFact') AS j;

        /* No options given: the correct answer is the only stored option (wrong answers are picked per video). */
        UPDATE #Raw SET Options = N'["' + STRING_ESCAPE(CorrectAnswer, 'json') + N'"]'
        WHERE (Options IS NULL OR ISJSON(Options) = 0 OR REPLACE(Options, N' ', N'') = N'[]') AND CorrectAnswer IS NOT NULL;

        UPDATE #Raw SET TooLong = NULLIF(CONCAT(
              CASE WHEN LEN(Question) > 500 THEN N'question > 500 characters; ' END,
              CASE WHEN LEN(Explanation) > 1000 THEN N'explanation > 1000 characters; ' END,
              CASE WHEN LEN(FunFact) > 500 THEN N'fun fact > 500 characters; ' END,
              CASE WHEN LEN(CorrectAnswer) > 200 THEN N'answer > 200 characters; ' END,
              CASE WHEN LEN(Category) > 100 OR LEN(Difficulty) > 50 OR LEN(SubCategory) > 150 OR LEN(QuestionType) > 50
                   OR LEN(SourceRef) > 50 THEN N'category/sub-category/difficulty/type/id too long; ' END), N'');

        INSERT ingest.StagingQuestion (BatchId, RowNumber, SourceLine, SourceRef, CategoryText, SubCategoryText, DifficultyText,
                                       QuestionTypeText, IsTrap, QuestionText, CorrectAnswerText, Explanation, FunFact, Message)
        SELECT @BatchId, RowNumber, SourceLine, LEFT(SourceRef, 50), LEFT(Category, 100), LEFT(SubCategory, 150), LEFT(Difficulty, 50),
               LEFT(QuestionType, 50), IsTrap, LEFT(Question, 500), LEFT(CorrectAnswer, 200), LEFT(Explanation, 1000),
               LEFT(FunFact, 500), TooLong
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
        IF @CreateCategories = 1
            INSERT ref.Category (Code, Name, DefaultThemeId)
            SELECT DISTINCT LEFT(UPPER(REPLACE(content.fn_NormaliseText(sq.CategoryText), N' ', N'_')), 50), sq.CategoryText,
                   (SELECT ThemeId FROM ref.Theme WHERE Code = CAST(ISNULL((SELECT SettingValue FROM ref.Setting
                                                                             WHERE SettingKey = 'DefaultThemeCode'), N'generalknowledge') AS varchar(50)))
            FROM ingest.StagingQuestion AS sq
            WHERE sq.BatchId = @BatchId AND sq.CategoryText IS NOT NULL
              AND NOT EXISTS (SELECT 1 FROM ref.Category AS c WHERE c.Code = sq.CategoryText OR c.Name = sq.CategoryText)
              AND NOT EXISTS (SELECT 1 FROM ref.CategoryAlias AS a WHERE a.Alias = sq.CategoryText);

        UPDATE sq SET
            CategoryId = COALESCE(
                (SELECT c.CategoryId FROM ref.Category AS c WHERE c.Code = sq.CategoryText OR c.Name = sq.CategoryText),
                (SELECT a.CategoryId FROM ref.CategoryAlias AS a WHERE a.Alias = sq.CategoryText)),
            DifficultyId = COALESCE(
                (SELECT d.DifficultyId FROM ref.Difficulty AS d
                 WHERE d.Code = sq.DifficultyText OR d.Name = sq.DifficultyText
                    OR CAST(d.SortOrder AS nvarchar(10)) = sq.DifficultyText),
                (SELECT a.DifficultyId FROM ref.DifficultyAlias AS a WHERE a.Alias = sq.DifficultyText)),
            NormalisedQuestion = LEFT(content.fn_NormaliseText(sq.QuestionText), 500),
            NormalisedAnswer   = LEFT(content.fn_NormaliseAnswer(sq.CorrectAnswerText), 200)
        FROM ingest.StagingQuestion AS sq
        WHERE sq.BatchId = @BatchId;

        UPDATE ingest.StagingQuestion
        SET DedupHash = CAST(HASHBYTES('SHA2_256', CONCAT(NormalisedQuestion, N'|', NormalisedAnswer)) AS binary(32))
        WHERE BatchId = @BatchId AND NormalisedQuestion <> N'' AND NormalisedAnswer <> N'';

        /* Sub-categories and question types are free text: new ones are added (only for valid categories). */
        INSERT ref.SubCategory (CategoryId, Name)
        SELECT DISTINCT sq.CategoryId, sq.SubCategoryText
        FROM ingest.StagingQuestion AS sq
        WHERE sq.BatchId = @BatchId AND sq.CategoryId IS NOT NULL AND sq.SubCategoryText IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM ref.SubCategory AS x WHERE x.CategoryId = sq.CategoryId AND x.Name = sq.SubCategoryText);

        INSERT ref.QuestionType (Code)
        SELECT DISTINCT sq.QuestionTypeText
        FROM ingest.StagingQuestion AS sq
        WHERE sq.BatchId = @BatchId AND sq.QuestionTypeText IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM ref.QuestionType AS x WHERE x.Code = sq.QuestionTypeText);

        UPDATE sq SET
            SubCategoryId  = (SELECT x.SubCategoryId FROM ref.SubCategory AS x WHERE x.CategoryId = sq.CategoryId AND x.Name = sq.SubCategoryText),
            QuestionTypeId = (SELECT x.QuestionTypeId FROM ref.QuestionType AS x WHERE x.Code = sq.QuestionTypeText)
        FROM ingest.StagingQuestion AS sq
        WHERE sq.BatchId = @BatchId;

        /* Token hash: significant words that are not already implied by the topic, plus the topic and answer.
           "Who is the god of the sea?" and "Which Greek figure is the god of the sea in Greek mythology?" in
           "Greek Mythology - Roles" both reduce to "god sea" + Greek Mythology + Poseidon, so they match;
           the Roman "god of the sea" (Neptune, Roman Mythology) does not. */
        UPDATE sq
        SET TokenHash = CASE WHEN k.TokenKey IS NOT NULL THEN
                CAST(HASHBYTES('SHA2_256', CONCAT(ctx.TopicKey, N'|', k.TokenKey, N'|', sq.NormalisedAnswer)) AS binary(32)) END
        FROM ingest.StagingQuestion AS sq
        JOIN ref.Category AS c ON c.CategoryId = sq.CategoryId
        LEFT JOIN ref.SubCategory AS sc ON sc.SubCategoryId = sq.SubCategoryId
        CROSS APPLY (SELECT TopicKey = content.fn_NormaliseText(CONCAT(c.Name, N' ', sc.GroupName))) AS ctx
        CROSS APPLY (SELECT TokenKey = STRING_AGG(CAST(t.Token AS nvarchar(1000)), N' ') WITHIN GROUP (ORDER BY t.Token)
                     FROM content.fn_Tokens(sq.NormalisedQuestion) AS t
                     WHERE t.Token NOT IN (SELECT ct.Token FROM content.fn_Tokens(ctx.TopicKey) AS ct)) AS k
        WHERE sq.BatchId = @BatchId AND sq.DedupHash IS NOT NULL;

        /* ---- 4. Validate -------------------------------------------------------------------------- */
        UPDATE sq SET Message = NULLIF(CONCAT(sq.Message,
              CASE WHEN sq.QuestionText IS NULL OR sq.NormalisedQuestion = N'' THEN N'question is missing; ' END,
              CASE WHEN sq.CorrectAnswerText IS NULL THEN N'correct answer is missing; ' END,
              CASE WHEN sq.CategoryText IS NULL THEN N'category is missing; '
                   WHEN sq.CategoryId IS NULL THEN CONCAT(N'unknown category "', sq.CategoryText, N'"; ') END,
              CASE WHEN sq.DifficultyText IS NULL THEN N'difficulty is missing; '
                   WHEN sq.DifficultyId IS NULL THEN CONCAT(N'unknown difficulty "', sq.DifficultyText, N'"; ') END,
              CASE WHEN o.OptionCount > 4 THEN CONCAT(N'has ', o.OptionCount, N' options (at most 4); ') END,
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

        /* Same significant words and same answer = the same question reworded with filler
           ("Which figure is ... in Greek mythology?" vs "Who is ...?"): treated as a duplicate too. */
        WITH d AS (
            SELECT sq.StagingQuestionId, sq.Message, sq.IngestOutcomeId,
                   FirstRow = FIRST_VALUE(sq.RowNumber) OVER (PARTITION BY sq.TokenHash ORDER BY sq.RowNumber),
                   rn = ROW_NUMBER() OVER (PARTITION BY sq.TokenHash ORDER BY sq.RowNumber)
            FROM ingest.StagingQuestion AS sq
            WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId IS NULL AND sq.TokenHash IS NOT NULL)
        UPDATE d SET IngestOutcomeId = @OutFileDup,
                     Message = CONCAT(N'same question (only filler words differ) and answer as row ', FirstRow, N' of this file')
        WHERE rn > 1;

        UPDATE sq SET IngestOutcomeId = @OutExactDup, MatchedQuestionId = q.QuestionId, MatchScore = 1,
               Message = CONCAT(N'same as question ', q.QuestionId, N' apart from filler words',
                                CASE WHEN q.QuestionStatusId = @QRejected THEN N' (previously rejected)' END)
        FROM ingest.StagingQuestion AS sq
        CROSS APPLY (SELECT TOP (1) q2.QuestionId, q2.QuestionStatusId FROM content.Question AS q2
                     WHERE q2.TokenHash = sq.TokenHash ORDER BY q2.QuestionId) AS q
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId IS NULL AND sq.TokenHash IS NOT NULL;

        /* A duplicate can still add what the existing question lacks: trap flag, sub-category, type, explanation,
           or a new fun fact. */
        UPDATE q SET
            IsTrap         = COALESCE(q.IsTrap, d.IsTrap),
            SubCategoryId  = COALESCE(q.SubCategoryId, d.SubCategoryId),
            QuestionTypeId = COALESCE(q.QuestionTypeId, d.QuestionTypeId),
            Explanation    = COALESCE(q.Explanation, d.Explanation),
            UpdatedAt      = SYSUTCDATETIME()
        FROM content.Question AS q
        JOIN (SELECT MatchedQuestionId, IsTrap = MAX(CAST(IsTrap AS tinyint)), SubCategoryId = MIN(SubCategoryId),
                     QuestionTypeId = MIN(QuestionTypeId), Explanation = MIN(Explanation)
              FROM ingest.StagingQuestion WHERE BatchId = @BatchId AND IngestOutcomeId = @OutExactDup
              GROUP BY MatchedQuestionId) AS d ON d.MatchedQuestionId = q.QuestionId
        WHERE (q.IsTrap IS NULL AND d.IsTrap IS NOT NULL) OR (q.SubCategoryId IS NULL AND d.SubCategoryId IS NOT NULL)
           OR (q.QuestionTypeId IS NULL AND d.QuestionTypeId IS NOT NULL) OR (q.Explanation IS NULL AND d.Explanation IS NOT NULL);

        /* Prefer wording that names its topic: if the bank has "Who is the god of the sea?" and this file has
           "Who is the god of the sea in Greek mythology?", the bank question takes the clearer wording (shortest
           variant that names the topic), as long as it has not been used in a video yet. */
        WITH Candidate AS (
            -- rows matched to the bank, plus their own repeats later in this file
            SELECT sq.RowNumber, sq.QuestionText, sq.NormalisedQuestion, sq.DedupHash, sq.SubCategoryId,
                   MatchedQuestionId = COALESCE(sq.MatchedQuestionId,
                       (SELECT TOP (1) m.MatchedQuestionId FROM ingest.StagingQuestion AS m
                        WHERE m.BatchId = @BatchId AND m.IngestOutcomeId = @OutExactDup
                          AND (m.TokenHash = sq.TokenHash OR m.DedupHash = sq.DedupHash)))
            FROM ingest.StagingQuestion AS sq
            WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId IN (@OutExactDup, @OutFileDup)),
        Better AS (
            SELECT sq.MatchedQuestionId, sq.QuestionText, sq.NormalisedQuestion, sq.DedupHash,
                   rn = ROW_NUMBER() OVER (PARTITION BY sq.MatchedQuestionId ORDER BY LEN(sq.QuestionText), sq.RowNumber)
            FROM Candidate AS sq
            JOIN content.Question AS q ON q.QuestionId = sq.MatchedQuestionId
            JOIN ref.SubCategory AS sc ON sc.SubCategoryId = COALESCE(q.SubCategoryId, sq.SubCategoryId)
            CROSS APPLY (SELECT Topic = content.fn_NormaliseText(sc.GroupName)) AS t
            WHERE sq.DedupHash <> q.DedupHash
              AND LEN(t.Topic) > 0
              AND CHARINDEX(t.Topic, sq.NormalisedQuestion) > 0 AND CHARINDEX(t.Topic, q.NormalisedText) = 0
              AND NOT EXISTS (SELECT 1 FROM video.VideoQuestion AS vq WHERE vq.QuestionId = q.QuestionId)
              AND NOT EXISTS (SELECT 1 FROM content.Question AS x WHERE x.DedupHash = sq.DedupHash))
        UPDATE q SET
            Notes          = LEFT(CONCAT(N'Reworded from "', q.QuestionText, N'" (batch ', @BatchId, N')'), 500),
            QuestionText   = b.QuestionText,
            NormalisedText = b.NormalisedQuestion,
            DedupHash      = b.DedupHash,
            UpdatedAt      = SYSUTCDATETIME()
        OUTPUT inserted.QuestionId INTO #Reworded (QuestionId)
        FROM content.Question AS q
        JOIN Better AS b ON b.MatchedQuestionId = q.QuestionId AND b.rn = 1;

        DELETE t FROM content.QuestionToken AS t JOIN #Reworded AS r ON r.QuestionId = t.QuestionId;
        INSERT content.QuestionToken (QuestionId, Token)
        SELECT q.QuestionId, tk.Token
        FROM content.Question AS q JOIN #Reworded AS r ON r.QuestionId = q.QuestionId
        CROSS APPLY content.fn_Tokens(q.NormalisedText) AS tk;

        UPDATE sq SET Message = CONCAT(sq.Message, N'; its wording replaced the less specific bank wording')
        FROM ingest.StagingQuestion AS sq
        JOIN content.Question AS q ON q.QuestionId = sq.MatchedQuestionId AND q.DedupHash = sq.DedupHash
        JOIN #Reworded AS r ON r.QuestionId = q.QuestionId
        WHERE sq.BatchId = @BatchId;

        INSERT content.FunFact (QuestionId, FactText)
        SELECT DISTINCT sq.MatchedQuestionId, sq.FunFact
        FROM ingest.StagingQuestion AS sq
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId = @OutExactDup AND sq.FunFact IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM content.FunFact AS f WHERE f.QuestionId = sq.MatchedQuestionId AND f.FactText = sq.FunFact);

        /* ---- 6. Insert new answers, questions, options, fun facts and tokens ---------------------- */
        INSERT content.Answer (AnswerText, NormalisedText)
        SELECT DISTINCT so.OptionText COLLATE Latin1_General_100_CS_AS, so.NormalisedText
        FROM ingest.StagingOption AS so
        JOIN ingest.StagingQuestion AS sq ON sq.StagingQuestionId = so.StagingQuestionId
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId IS NULL
          AND NOT EXISTS (SELECT 1 FROM content.Answer AS a WHERE a.AnswerText = so.OptionText COLLATE Latin1_General_100_CS_AS);

        /* Identity values follow the ORDER BY, so earlier rows of the file get lower QuestionIds. */
        INSERT content.Question (CategoryId, SubCategoryId, DifficultyId, QuestionTypeId, QuestionStatusId, IsTrap, QuestionText,
                                 Explanation, NormalisedText, DedupHash, TokenHash, SourceBatchId, SourceRowNumber, SourceRef)
        SELECT sq.CategoryId, sq.SubCategoryId, sq.DifficultyId, sq.QuestionTypeId, @QActive, sq.IsTrap, sq.QuestionText,
               sq.Explanation, sq.NormalisedQuestion, sq.DedupHash, sq.TokenHash, @BatchId, sq.RowNumber, sq.SourceRef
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
        CREATE TABLE #Similar (QuestionId int, SimilarQuestionId int, Score decimal(5,4), MatchReason varchar(30),
                               Decision varchar(20) NULL, Note nvarchar(200) NULL);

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

        /* Automatic triage (setting AutoResolveSimilar = 1, the default), so people only see real doubts:
             - same answer, and one question's significant words are all in the other
               ("Multiply 43 by 17." / "What is 43 x 17?")                        -> Duplicate: the new one is rejected
             - same answer, each question has words the other lacks
               ("Main language of Lebanon?" / "... of Palestine?", both Arabic)     -> Related: kept, shared cooldown
             - different answers that share no word
               ("Chemical symbol Hg?" Mercury / "Chemical symbol S?" Sulfur)       -> Distinct: kept, no link
             - everything else (same wording with a different answer, answers that overlap such as
               "Orville Wright" / "Wright brothers")                                -> Pending: a person decides  */
        UPDATE s SET
            Decision = d.Decision,
            Note = CASE d.Decision
                       WHEN 'Duplicate' THEN N'Automatic: same answer and the same significant words'
                       WHEN 'Related'   THEN N'Automatic: same answer, similar wording'
                       WHEN 'Distinct'  THEN N'Automatic: similar wording, unrelated answers' END
        FROM #Similar AS s
        JOIN content.vQuestionAnswer AS na ON na.QuestionId = s.QuestionId
        JOIN content.vQuestionAnswer AS oa ON oa.QuestionId = s.SimilarQuestionId
        CROSS APPLY (SELECT Decision = CASE
            WHEN @AutoResolve = 0 OR s.MatchReason = 'SameQuestionDifferentAnswer' THEN 'Pending'
            WHEN s.MatchReason = 'SimilarWordingSameAnswer'
                 AND (NOT EXISTS (SELECT 1 FROM content.QuestionToken AS a WHERE a.QuestionId = s.QuestionId
                                  AND NOT EXISTS (SELECT 1 FROM content.QuestionToken AS b WHERE b.QuestionId = s.SimilarQuestionId AND b.Token = a.Token))
                   OR NOT EXISTS (SELECT 1 FROM content.QuestionToken AS b WHERE b.QuestionId = s.SimilarQuestionId
                                  AND NOT EXISTS (SELECT 1 FROM content.QuestionToken AS a WHERE a.QuestionId = s.QuestionId AND a.Token = b.Token)))
                THEN 'Duplicate'
            WHEN s.MatchReason = 'SimilarWordingSameAnswer' THEN 'Related'
            WHEN NOT EXISTS (SELECT 1 FROM content.fn_Tokens(na.NormalisedAnswer) AS x
                                             JOIN content.fn_Tokens(oa.NormalisedAnswer) AS y ON y.Token = x.Token) THEN 'Distinct'
            ELSE 'Pending' END) AS d;

        -- A question rejected as a duplicate needs no other decisions
        UPDATE s SET Decision = 'Closed', Note = N'Automatic: closed because the question was rejected as a duplicate'
        FROM #Similar AS s
        WHERE s.Decision <> 'Duplicate'
          AND EXISTS (SELECT 1 FROM #Similar AS d WHERE d.QuestionId = s.QuestionId AND d.Decision = 'Duplicate');

        INSERT content.QuestionSimilarity (QuestionId, SimilarQuestionId, Score, MatchReason, SimilarityStatusId, DetectedBatchId,
                                           ReviewedAt, ReviewedBy, ReviewNotes)
        SELECT s.QuestionId, s.SimilarQuestionId, s.Score, s.MatchReason, ss.SimilarityStatusId, @BatchId,
               CASE WHEN s.Decision <> 'Pending' THEN SYSUTCDATETIME() END,
               CASE WHEN s.Decision <> 'Pending' THEN N'auto' END, s.Note
        FROM #Similar AS s
        JOIN ref.SimilarityStatus AS ss ON ss.Code = s.Decision;

        UPDATE q SET QuestionStatusId = @QRejected, UpdatedAt = SYSUTCDATETIME(),
               Notes = CONCAT(N'Duplicate of question ', d.SimilarQuestionId, N' (automatic)')
        FROM content.Question AS q
        CROSS APPLY (SELECT TOP (1) s.SimilarQuestionId FROM #Similar AS s
                     WHERE s.QuestionId = q.QuestionId AND s.Decision = 'Duplicate' ORDER BY s.Score DESC, s.SimilarQuestionId) AS d
        WHERE q.SourceBatchId = @BatchId;

        UPDATE sq SET IngestOutcomeId = @OutNearDup, MatchedQuestionId = best.SimilarQuestionId, MatchScore = best.Score,
               Message = CONCAT(N'near-duplicate of question ', best.SimilarQuestionId, N' (same answer and the same significant words); rejected')
        FROM ingest.StagingQuestion AS sq
        CROSS APPLY (SELECT TOP (1) s.SimilarQuestionId, s.Score FROM #Similar AS s
                     WHERE s.QuestionId = sq.QuestionId AND s.Decision = 'Duplicate' ORDER BY s.Score DESC, s.SimilarQuestionId) AS best
        WHERE sq.BatchId = @BatchId AND sq.IngestOutcomeId = @OutInserted;

        DELETE #Similar WHERE Decision <> 'Pending';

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
                            RowsDuplicate = SUM(CASE WHEN IngestOutcomeId IN (@OutExactDup, @OutFileDup, @OutNearDup) THEN 1 ELSE 0 END),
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
