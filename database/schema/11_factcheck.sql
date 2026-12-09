/*
    QuizBlitz question database - 11 Fact checking

    Questions are checked against open reference sources (Wikidata, MusicBrainz, TMDb/OMDb, REST Countries,
    Jolpica F1) by `npm run factcheck`, and again for every question that goes into a quiz set by `npm run db:export`.
    The scripts do the lookups; the database keeps the results:

    content.usp_RecordFactChecks   Saves a batch of check results (JSON) and updates each question's current state.
    content.usp_ResolveFactCheck   Review decision: the question is correct / change its answer / retire it / check again.
    content.vFactCheckQueue        Questions waiting for a review (Disputed first, then Unconfirmed).
    content.vFactCheckSummary      Counts per category and status.
    content.vFactCheckHistory      Every check, newest first.
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO


/*
    @Checks: JSON array of
      { "questionId": 12, "status": "Verified", "checker": "wikidata:capital", "source": "Wikidata",
        "sourceUrl": "...", "sourceSays": "Canberra", "detail": "...", "timeSensitive": false,
        "answer": "Canberra", "videoId": null }
    @Context: bank | build.

    A result is logged but does not change the question's current status when
      - the source could not be reached (SourceError) and the question already has a result, or
      - a person confirmed the question (ManualVerifiedUntil is in the future) and the result is anything but Verified.
*/
CREATE OR ALTER PROCEDURE content.usp_RecordFactChecks
    @Checks     nvarchar(max),
    @Context    varchar(10) = 'bank',
    @CheckedBy  nvarchar(128) = N'auto'
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    IF @Context NOT IN ('bank', 'build') THROW 50140, N'@Context must be bank or build.', 1;

    DECLARE @Verified tinyint = (SELECT FactCheckStatusId FROM ref.FactCheckStatus WHERE Code = 'Verified'),
            @SourceError tinyint = (SELECT FactCheckStatusId FROM ref.FactCheckStatus WHERE Code = 'SourceError'),
            @Now datetime2(0) = SYSUTCDATETIME();

    CREATE TABLE #In (Seq int, QuestionId int, StatusId tinyint, StatusCode varchar(20), Checker varchar(50), Source nvarchar(100),
                      SourceUrl nvarchar(1000), SourceSays nvarchar(500), Detail nvarchar(1000), TimeSensitive bit,
                      Answer nvarchar(200), VideoId int, Applied bit, FactCheckId int);
    INSERT #In (Seq, QuestionId, StatusCode, StatusId, Checker, Source, SourceUrl, SourceSays, Detail, TimeSensitive, Answer, VideoId)
    SELECT CAST(j.[key] AS int), x.questionId, x.status, s.FactCheckStatusId, LEFT(x.checker, 50), LEFT(x.source, 100),
           LEFT(x.sourceUrl, 1000), LEFT(x.sourceSays, 500), LEFT(x.detail, 1000), ISNULL(x.timeSensitive, 0),
           LEFT(x.answer, 200), x.videoId
    FROM OPENJSON(@Checks) AS j
    CROSS APPLY OPENJSON(j.[value]) WITH (
        questionId int, status varchar(20), checker nvarchar(100), source nvarchar(200), sourceUrl nvarchar(2000),
        sourceSays nvarchar(1000), detail nvarchar(2000), timeSensitive bit, answer nvarchar(400), videoId int) AS x
    LEFT JOIN ref.FactCheckStatus AS s ON s.Code = x.status;

    IF EXISTS (SELECT 1 FROM #In WHERE StatusId IS NULL)
        THROW 50141, N'Unknown fact-check status in @Checks (see ref.FactCheckStatus).', 1;
    IF EXISTS (SELECT 1 FROM #In AS i WHERE NOT EXISTS (SELECT 1 FROM content.Question AS q WHERE q.QuestionId = i.QuestionId))
        THROW 50142, N'Unknown question id in @Checks.', 1;

    UPDATE i SET Applied = CASE
            WHEN i.StatusId = @SourceError AND q.FactCheckStatusId IS NOT NULL THEN 0
            WHEN i.StatusId <> @Verified AND q.ManualVerifiedUntil > @Now THEN 0
            ELSE 1 END
    FROM #In AS i JOIN content.Question AS q ON q.QuestionId = i.QuestionId;

    BEGIN TRANSACTION;

    DECLARE @Ids TABLE (FactCheckId int, QuestionId int, Seq int);
    MERGE content.FactCheck AS t
    USING #In AS i ON 1 = 0
    WHEN NOT MATCHED THEN
        INSERT (QuestionId, FactCheckStatusId, CheckedAt, CheckedBy, Context, VideoId, Checker, Source, SourceUrl, CheckedAnswer,
                SourceSays, Detail, IsTimeSensitive, Applied)
        VALUES (i.QuestionId, i.StatusId, @Now, @CheckedBy, @Context, i.VideoId, i.Checker, i.Source, i.SourceUrl, i.Answer,
                i.SourceSays, i.Detail, i.TimeSensitive, i.Applied)
    OUTPUT inserted.FactCheckId, inserted.QuestionId, i.Seq INTO @Ids;

    UPDATE i SET FactCheckId = x.FactCheckId FROM #In AS i JOIN @Ids AS x ON x.Seq = i.Seq;

    /* The time-sensitive flag is kept up to date by every check that recognised the question. */
    WITH Last AS (SELECT *, rn = ROW_NUMBER() OVER (PARTITION BY QuestionId ORDER BY Seq DESC) FROM #In)
    UPDATE q SET
        FactCheckStatusId = CASE WHEN l.Applied = 1 THEN l.StatusId ELSE q.FactCheckStatusId END,
        FactCheckedAt     = CASE WHEN l.Applied = 1 THEN @Now ELSE q.FactCheckedAt END,
        FactCheckSource   = CASE WHEN l.Applied = 1 THEN l.Source ELSE q.FactCheckSource END,
        LastFactCheckId   = CASE WHEN l.Applied = 1 THEN l.FactCheckId ELSE q.LastFactCheckId END,
        IsTimeSensitive   = CASE WHEN l.StatusId = @SourceError THEN COALESCE(q.IsTimeSensitive, l.TimeSensitive) ELSE l.TimeSensitive END,
        UpdatedAt         = @Now
    FROM content.Question AS q JOIN Last AS l ON l.QuestionId = q.QuestionId AND l.rn = 1;

    COMMIT TRANSACTION;

    SELECT i.QuestionId, Status = i.StatusCode, i.Applied, CurrentStatus = s.Code, i.FactCheckId
    FROM #In AS i
    JOIN content.Question AS q ON q.QuestionId = i.QuestionId
    LEFT JOIN ref.FactCheckStatus AS s ON s.FactCheckStatusId = q.FactCheckStatusId
    ORDER BY i.Seq;
END;
GO

/*
    Review decision for a question in content.vFactCheckQueue (or any question):
      Correct       the question is right (the source is wrong or incomplete). Automatic disagreements are then logged
                    but not applied for FactCheckManualDays (FactCheckManualDaysTimeSensitive if time-sensitive),
                    or @ValidDays.
      ChangeAnswer  @NewAnswer is the right answer: the question is updated and counts as verified by you. Not allowed
                    for a question already in a rendered or published video (retire it and import a corrected one).
                    Planned videos using it get their options refreshed.
      Retire        never use the question again (history kept).
      Recheck       forget the current result so the next `npm run factcheck` checks it again.
*/
CREATE OR ALTER PROCEDURE content.usp_ResolveFactCheck
    @QuestionId  int,
    @Decision    varchar(20),
    @NewAnswer   nvarchar(200) = NULL,
    @Notes       nvarchar(500) = NULL,
    @ValidDays   int = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    IF @Decision NOT IN ('Correct', 'ChangeAnswer', 'Retire', 'Recheck')
        THROW 50150, N'@Decision must be Correct, ChangeAnswer, Retire or Recheck.', 1;
    IF NOT EXISTS (SELECT 1 FROM content.Question WHERE QuestionId = @QuestionId) THROW 50151, N'Question not found.', 1;

    DECLARE @Now datetime2(0) = SYSUTCDATETIME(), @Who nvarchar(128) = SUSER_SNAME(),
            @Verified tinyint = (SELECT FactCheckStatusId FROM ref.FactCheckStatus WHERE Code = 'Verified'),
            @CurrentStatus tinyint, @TimeSensitive bit, @OldAnswer nvarchar(200);
    SELECT @CurrentStatus = q.FactCheckStatusId, @TimeSensitive = COALESCE(q.TimeSensitiveOverride, q.IsTimeSensitive, 0),
           @OldAnswer = qa.AnswerText
    FROM content.Question AS q LEFT JOIN content.vQuestionAnswer AS qa ON qa.QuestionId = q.QuestionId
    WHERE q.QuestionId = @QuestionId;

    IF @ValidDays IS NULL
        SET @ValidDays = CASE WHEN @TimeSensitive = 1 THEN CAST(ref.fn_SettingDecimal('FactCheckManualDaysTimeSensitive', 90) AS int)
                              ELSE CAST(ref.fn_SettingDecimal('FactCheckManualDays', 3650) AS int) END;

    BEGIN TRANSACTION;

    IF @Decision = 'ChangeAnswer'
    BEGIN
        IF NULLIF(LTRIM(RTRIM(@NewAnswer)), N'') IS NULL THROW 50152, N'@NewAnswer is required for ChangeAnswer.', 1;
        SET @NewAnswer = LTRIM(RTRIM(@NewAnswer));
        IF EXISTS (SELECT 1 FROM video.VideoQuestion AS vq JOIN video.Video AS v ON v.VideoId = vq.VideoId
                   JOIN ref.VideoStatus AS s ON s.VideoStatusId = v.VideoStatusId
                   WHERE vq.QuestionId = @QuestionId AND s.Code IN ('Rendered', 'Published'))
            THROW 50153, N'This question is in a rendered or published video, so its answer cannot change. Retire it and import a corrected question.', 1;

        DECLARE @NewNorm nvarchar(200) = LEFT(content.fn_NormaliseAnswer(@NewAnswer), 200),
                @NewHash binary(32);
        SELECT @NewHash = CAST(HASHBYTES('SHA2_256', CONCAT(q.NormalisedText, N'|', @NewNorm)) AS binary(32))
        FROM content.Question AS q WHERE q.QuestionId = @QuestionId;
        IF EXISTS (SELECT 1 FROM content.Question WHERE DedupHash = @NewHash AND QuestionId <> @QuestionId)
            THROW 50154, N'Another question already has this wording with that answer. Retire this one instead.', 1;

        DECLARE @AnswerId int = (SELECT AnswerId FROM content.Answer WHERE AnswerText = @NewAnswer);
        IF @AnswerId IS NULL
        BEGIN
            INSERT content.Answer (AnswerText, NormalisedText) VALUES (@NewAnswer, @NewNorm);
            SET @AnswerId = SCOPE_IDENTITY();
        END;

        IF EXISTS (SELECT 1 FROM content.QuestionOption WHERE QuestionId = @QuestionId AND AnswerId = @AnswerId)
        BEGIN
            /* It was one of the wrong options: the old correct answer becomes a wrong option. */
            UPDATE content.QuestionOption SET IsCorrect = 0 WHERE QuestionId = @QuestionId AND IsCorrect = 1;
            UPDATE content.QuestionOption SET IsCorrect = 1 WHERE QuestionId = @QuestionId AND AnswerId = @AnswerId;
        END
        ELSE
            UPDATE content.QuestionOption SET AnswerId = @AnswerId WHERE QuestionId = @QuestionId AND IsCorrect = 1;

        /* Same token hash as an import would give (see ingest.usp_IngestFile), with the new answer. */
        UPDATE q SET
            DedupHash = @NewHash,
            TokenHash = CASE WHEN k.TokenKey IS NOT NULL THEN
                CAST(HASHBYTES('SHA2_256', CONCAT(ctx.TopicKey, N'|', k.TokenKey, N'|', @NewNorm)) AS binary(32)) END,
            Notes = LEFT(CONCAT(q.Notes + N' ', N'Answer changed after fact check (was: ', @OldAnswer, N').'), 500),
            UpdatedAt = @Now
        FROM content.Question AS q
        JOIN ref.Category AS c ON c.CategoryId = q.CategoryId
        LEFT JOIN ref.SubCategory AS sc ON sc.SubCategoryId = q.SubCategoryId
        CROSS APPLY (SELECT TopicKey = content.fn_NormaliseText(CONCAT(c.Name, N' ', sc.GroupName))) AS ctx
        CROSS APPLY (SELECT TokenKey = STRING_AGG(CAST(t.Token AS nvarchar(1000)), N' ') WITHIN GROUP (ORDER BY t.Token)
                     FROM content.fn_Tokens(q.NormalisedText) AS t
                     WHERE t.Token NOT IN (SELECT ct.Token FROM content.fn_Tokens(ctx.TopicKey) AS ct)) AS k
        WHERE q.QuestionId = @QuestionId;

        /* Planned videos with this question show the new answer among their options. */
        DECLARE @V int, @P tinyint, @Count int;
        DECLARE planned CURSOR LOCAL FAST_FORWARD FOR
            SELECT vq.VideoId, vq.Position FROM video.VideoQuestion AS vq JOIN video.Video AS v ON v.VideoId = vq.VideoId
            JOIN ref.VideoStatus AS s ON s.VideoStatusId = v.VideoStatusId
            WHERE vq.QuestionId = @QuestionId AND s.Code = 'Planned';
        OPEN planned;
        FETCH NEXT FROM planned INTO @V, @P;
        WHILE @@FETCH_STATUS = 0
        BEGIN
            DELETE video.VideoQuestionOption WHERE VideoId = @V AND Position = @P;
            EXEC video.usp_FillVideoOptions @VideoId = @V, @Position = @P, @OptionCount = @Count OUTPUT;
            FETCH NEXT FROM planned INTO @V, @P;
        END;
        CLOSE planned; DEALLOCATE planned;
    END;

    IF @Decision IN ('Correct', 'ChangeAnswer')
    BEGIN
        INSERT content.FactCheck (QuestionId, FactCheckStatusId, CheckedAt, CheckedBy, Context, Checker, Source, CheckedAnswer,
                                  SourceSays, Detail, IsTimeSensitive, Applied)
        SELECT @QuestionId, @Verified, @Now, @Who, 'manual', 'manual', N'Manual review', qa.AnswerText, NULL,
               LEFT(CONCAT(CASE WHEN @Decision = 'ChangeAnswer' THEN CONCAT(N'Answer changed from "', @OldAnswer, N'". ') END,
                           N'Confirmed for ', @ValidDays, N' days. ', @Notes), 1000),
               @TimeSensitive, 1
        FROM content.vQuestionAnswer AS qa WHERE qa.QuestionId = @QuestionId;

        UPDATE content.Question
        SET FactCheckStatusId = @Verified, FactCheckedAt = @Now, FactCheckSource = N'Manual review',
            LastFactCheckId = (SELECT MAX(FactCheckId) FROM content.FactCheck WHERE QuestionId = @QuestionId),
            ManualVerifiedUntil = DATEADD(day, @ValidDays, @Now), UpdatedAt = @Now
        WHERE QuestionId = @QuestionId;
    END
    ELSE IF @Decision = 'Retire'
    BEGIN
        INSERT content.FactCheck (QuestionId, FactCheckStatusId, CheckedAt, CheckedBy, Context, Checker, Source, CheckedAnswer, Detail,
                                  IsTimeSensitive, Applied)
        VALUES (@QuestionId, ISNULL(@CurrentStatus, (SELECT FactCheckStatusId FROM ref.FactCheckStatus WHERE Code = 'Disputed')),
                @Now, @Who, 'manual', 'manual', N'Manual review', @OldAnswer, LEFT(CONCAT(N'Retired. ', @Notes), 1000), @TimeSensitive, 0);
        UPDATE content.Question
        SET QuestionStatusId = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'Retired'),
            Notes = LEFT(CONCAT(Notes + N' ', N'Retired after fact check.'), 500), UpdatedAt = @Now
        WHERE QuestionId = @QuestionId;
    END
    ELSE /* Recheck */
        UPDATE content.Question
        SET FactCheckStatusId = NULL, FactCheckedAt = NULL, FactCheckSource = NULL, LastFactCheckId = NULL,
            ManualVerifiedUntil = NULL, UpdatedAt = @Now
        WHERE QuestionId = @QuestionId;

    COMMIT TRANSACTION;

    SELECT q.QuestionId, q.QuestionText, CorrectAnswer = qa.AnswerText, Status = s.Code, FactCheck = fs.Code, q.ManualVerifiedUntil
    FROM content.Question AS q
    JOIN ref.QuestionStatus AS s ON s.QuestionStatusId = q.QuestionStatusId
    LEFT JOIN ref.FactCheckStatus AS fs ON fs.FactCheckStatusId = q.FactCheckStatusId
    LEFT JOIN content.vQuestionAnswer AS qa ON qa.QuestionId = q.QuestionId
    WHERE q.QuestionId = @QuestionId;
END;
GO

/* Questions waiting for a fact-check review: Disputed (kept out of videos) first, then Unconfirmed. */
CREATE OR ALTER VIEW content.vFactCheckQueue
AS
SELECT
    q.QuestionId,
    FactCheck       = fs.Code,
    Category        = c.Name,
    SubCategory     = sc.Name,
    q.QuestionText,
    OurAnswer       = qa.AnswerText,
    SourceSays      = fc.SourceSays,
    fc.Detail,
    fc.Source,
    fc.SourceUrl,
    fc.Checker,
    q.FactCheckedAt,
    IsTimeSensitive = COALESCE(q.TimeSensitiveOverride, q.IsTimeSensitive, 0),
    QuestionStatus  = s.Code,
    Priority        = CASE fs.Code WHEN 'Disputed' THEN 1 ELSE 2 END
FROM content.Question AS q
JOIN ref.FactCheckStatus AS fs ON fs.FactCheckStatusId = q.FactCheckStatusId AND fs.InReviewQueue = 1
JOIN ref.QuestionStatus AS s ON s.QuestionStatusId = q.QuestionStatusId AND s.Code IN ('Active', 'PendingReview')
JOIN ref.Category AS c ON c.CategoryId = q.CategoryId
LEFT JOIN ref.SubCategory AS sc ON sc.SubCategoryId = q.SubCategoryId
LEFT JOIN content.vQuestionAnswer AS qa ON qa.QuestionId = q.QuestionId
LEFT JOIN content.FactCheck AS fc ON fc.FactCheckId = q.LastFactCheckId;
GO

/* How much of the bank is checked, per category. */
CREATE OR ALTER VIEW content.vFactCheckSummary
AS
SELECT
    Category       = c.Name,
    Questions      = COUNT(*),
    Unchecked      = SUM(CASE WHEN q.FactCheckStatusId IS NULL THEN 1 ELSE 0 END),
    Verified       = SUM(CASE WHEN fs.Code = 'Verified' THEN 1 ELSE 0 END),
    Disputed       = SUM(CASE WHEN fs.Code = 'Disputed' THEN 1 ELSE 0 END),
    Unconfirmed    = SUM(CASE WHEN fs.Code = 'Unconfirmed' THEN 1 ELSE 0 END),
    NotFound       = SUM(CASE WHEN fs.Code = 'NotFound' THEN 1 ELSE 0 END),
    Unsupported    = SUM(CASE WHEN fs.Code = 'Unsupported' THEN 1 ELSE 0 END),
    ManualCheck    = SUM(CASE WHEN fs.Code = 'ManualCheck' THEN 1 ELSE 0 END),
    SourceError    = SUM(CASE WHEN fs.Code = 'SourceError' THEN 1 ELSE 0 END),
    TimeSensitive  = SUM(CASE WHEN COALESCE(q.TimeSensitiveOverride, q.IsTimeSensitive, 0) = 1 THEN 1 ELSE 0 END),
    LastCheckedAt  = MAX(q.FactCheckedAt)
FROM content.Question AS q
JOIN ref.Category AS c ON c.CategoryId = q.CategoryId
JOIN ref.QuestionStatus AS s ON s.QuestionStatusId = q.QuestionStatusId AND s.Code IN ('Active', 'PendingReview')
LEFT JOIN ref.FactCheckStatus AS fs ON fs.FactCheckStatusId = q.FactCheckStatusId
GROUP BY c.Name;
GO

CREATE OR ALTER VIEW content.vFactCheckHistory
AS
SELECT
    fc.FactCheckId, fc.QuestionId, q.QuestionText, fc.CheckedAnswer, Status = fs.Code, fc.Applied, fc.Context,
    Video = v.OutputName, fc.Checker, fc.Source, fc.SourceSays, fc.Detail, fc.SourceUrl, fc.IsTimeSensitive,
    fc.CheckedAt, fc.CheckedBy
FROM content.FactCheck AS fc
JOIN content.Question AS q ON q.QuestionId = fc.QuestionId
JOIN ref.FactCheckStatus AS fs ON fs.FactCheckStatusId = fc.FactCheckStatusId
LEFT JOIN video.Video AS v ON v.VideoId = fc.VideoId;
GO

IF OBJECT_ID(N'content.FK_FactCheck_Video', N'F') IS NULL
    ALTER TABLE content.FactCheck ADD CONSTRAINT FK_FactCheck_Video FOREIGN KEY (VideoId) REFERENCES video.Video (VideoId);
GO
