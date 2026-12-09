/*
    QuizBlitz question database - 09 Video procedures

    video.usp_PlanVideo          Picks questions and copy for one video (respecting cooldowns) and records it.
    video.usp_PlanSchedule       Plans many videos over a date range, rotating categories.
    video.usp_GetVideoJson       Returns a planned video as the quiz JSON the renderer consumes.
    video.usp_SetVideoStatus     Marks a video Rendered / Failed / Cancelled (Cancelled frees its questions).
    video.usp_RecordPublication  Records where and when a video was posted.
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO


CREATE OR ALTER PROCEDURE video.usp_PlanVideo
    @CategoryCode            varchar(50),
    @QuestionCount           tinyint,
    @ScheduledFor            date,
    @DifficultyCode          varchar(20)  = NULL,   -- NULL = any difficulty (the video is labelled with the most common one)
    @ThemeCode               varchar(50)  = NULL,   -- NULL = the category's default theme
    @OutputName              varchar(100) = NULL,   -- NULL = <category>-<yyyymmdd>-<videoId>
    @AllowOtherDifficulties  bit          = 0,      -- top up from other difficulties if there are not enough
    @Silent                  bit          = 0,      -- 1 = no result set (used by usp_PlanSchedule)
    @VideoId                 int          = NULL OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @CategoryId int, @CategoryName nvarchar(100), @ThemeId int, @DifficultyId tinyint, @DifficultyOrder tinyint,
            @QRejectedId tinyint = (SELECT QuestionStatusId FROM ref.QuestionStatus WHERE Code = 'Rejected');

    SELECT @CategoryId = c.CategoryId, @CategoryName = c.Name, @ThemeId = c.DefaultThemeId
    FROM ref.Category AS c WHERE (c.Code = @CategoryCode OR c.Name = @CategoryCode) AND c.IsActive = 1;
    IF @CategoryId IS NULL
    BEGIN
        DECLARE @UnknownCategory nvarchar(200) = CONCAT(N'Unknown or inactive category "', @CategoryCode, N'".');
        THROW 50100, @UnknownCategory, 1;
    END;

    IF @DifficultyCode IS NOT NULL
    BEGIN
        SELECT @DifficultyId = DifficultyId, @DifficultyOrder = SortOrder FROM ref.Difficulty
        WHERE Code = @DifficultyCode OR Name = @DifficultyCode OR CAST(SortOrder AS varchar(10)) = @DifficultyCode;
        IF @DifficultyId IS NULL THROW 50101, N'Unknown difficulty.', 1;
    END;

    IF @ThemeCode IS NOT NULL
    BEGIN
        SET @ThemeId = (SELECT ThemeId FROM ref.Theme WHERE Code = @ThemeCode AND IsActive = 1);
        IF @ThemeId IS NULL THROW 50102, N'Unknown or inactive theme.', 1;
    END;
    IF @ThemeId IS NULL THROW 50103, N'The category has no default theme; pass @ThemeCode.', 1;

    IF @QuestionCount NOT BETWEEN 1 AND 20 THROW 50104, N'@QuestionCount must be between 1 and 20.', 1;

    BEGIN TRANSACTION;

    /* One planner at a time, so two videos planned together cannot both take the same question. */
    EXEC sp_getapplock @Resource = N'QuizBlitz.Plan', @LockMode = 'Exclusive', @LockOwner = 'Transaction', @LockTimeout = 60000;

    /* ---- Candidate questions -------------------------------------------------------------------- */
    CREATE TABLE #Candidate (QuestionId int PRIMARY KEY, DifficultyId tinyint, DifficultyDistance int, NormalisedAnswer nvarchar(200),
                             TimesUsed int, LastUsedOn date, Shuffle uniqueidentifier DEFAULT NEWID());
    INSERT #Candidate (QuestionId, DifficultyId, DifficultyDistance, NormalisedAnswer, TimesUsed, LastUsedOn)
    SELECT a.QuestionId, a.DifficultyId,
           CASE WHEN @DifficultyId IS NULL OR a.DifficultyId = @DifficultyId THEN 0 ELSE ABS(d.SortOrder - @DifficultyOrder) END,
           a.NormalisedAnswer, a.TimesUsed, a.LastUsedOn
    FROM content.fn_AvailableQuestions(@ScheduledFor, @CategoryId) AS a
    JOIN ref.Difficulty AS d ON d.DifficultyId = a.DifficultyId
    WHERE @DifficultyId IS NULL OR a.DifficultyId = @DifficultyId OR @AllowOtherDifficulties = 1;

    /* ---- Pick one at a time: requested difficulty first, then least used, longest ago, random ----
       Within one video: no repeated correct answer and no two Related questions.                    */
    CREATE TABLE #Chosen (Position tinyint PRIMARY KEY, QuestionId int, NormalisedAnswer nvarchar(200));
    DECLARE @Position tinyint = 1, @Pick int;
    WHILE @Position <= @QuestionCount
    BEGIN
        SET @Pick = NULL;
        SELECT TOP (1) @Pick = c.QuestionId
        FROM #Candidate AS c
        WHERE NOT EXISTS (SELECT 1 FROM #Chosen AS x WHERE x.QuestionId = c.QuestionId OR x.NormalisedAnswer = c.NormalisedAnswer)
          AND NOT EXISTS (SELECT 1 FROM content.vRelatedQuestion AS r JOIN #Chosen AS x ON x.QuestionId = r.RelatedQuestionId
                          WHERE r.QuestionId = c.QuestionId)
        ORDER BY c.DifficultyDistance, c.TimesUsed, ISNULL(c.LastUsedOn, '19000101'), c.Shuffle;

        IF @Pick IS NULL BREAK;
        INSERT #Chosen (Position, QuestionId, NormalisedAnswer)
        SELECT @Position, QuestionId, NormalisedAnswer FROM #Candidate WHERE QuestionId = @Pick;
        SET @Position += 1;
    END;

    DECLARE @Found int = (SELECT COUNT(*) FROM #Chosen);
    IF @Found < @QuestionCount
    BEGIN
        ROLLBACK TRANSACTION;
        DECLARE @NotEnough nvarchar(400) = CONCAT(N'Not enough questions for a ', @QuestionCount, N'-question ', @CategoryName,
            CASE WHEN @DifficultyCode IS NOT NULL THEN CONCAT(N' (', @DifficultyCode, N')') END,
            N' video on ', CONVERT(char(10), @ScheduledFor, 23), N': only ', @Found,
            N' are out of cooldown. Add questions, shorten the cooldown in ref.CooldownRule, or allow other difficulties.');
        THROW 50105, @NotEnough, 1;
    END;

    /* Label: requested difficulty, or the most common one among the chosen questions. */
    IF @DifficultyId IS NULL OR @AllowOtherDifficulties = 1
        SELECT TOP (1) @DifficultyId = COALESCE(@DifficultyId, q.DifficultyId)
        FROM #Chosen AS x JOIN content.Question AS q ON q.QuestionId = x.QuestionId
        GROUP BY q.DifficultyId ORDER BY COUNT(*) DESC, q.DifficultyId DESC;

    /* ---- The video ------------------------------------------------------------------------------ */
    INSERT video.Video (OutputName, CategoryId, DifficultyId, ThemeId, VideoStatusId, QuestionCount, ScheduledFor)
    VALUES (COALESCE(@OutputName, CONVERT(varchar(36), NEWID())), @CategoryId, @DifficultyId, @ThemeId,
            (SELECT VideoStatusId FROM ref.VideoStatus WHERE Code = 'Planned'), @QuestionCount, @ScheduledFor);
    SET @VideoId = SCOPE_IDENTITY();

    IF @OutputName IS NULL
        UPDATE video.Video
        SET OutputName = CONCAT(LOWER((SELECT Code FROM ref.Category WHERE CategoryId = @CategoryId)), '-',
                                CONVERT(char(8), @ScheduledFor, 112), '-', @VideoId)
        WHERE VideoId = @VideoId;

    /* Questions, each with its least-used fun fact (if any). */
    INSERT video.VideoQuestion (VideoId, Position, QuestionId, FunFactId)
    SELECT @VideoId, x.Position, x.QuestionId,
           (SELECT TOP (1) f.FunFactId FROM content.FunFact AS f
            WHERE f.QuestionId = x.QuestionId AND f.IsActive = 1
            ORDER BY (SELECT COUNT(*) FROM video.VideoQuestion AS vq WHERE vq.FunFactId = f.FunFactId), NEWID())
    FROM #Chosen AS x;

    /* Options: the question's own options, topped up to OptionsPerQuestion with wrong answers taken from the
       correct answers of other questions. Most believable first: same sub-category, then same sub-category group
       (e.g. "Norse Mythology"), then same category; within each, questions that start with the same word
       (who / what / which ...), then random. Then everything is shuffled. */
    DECLARE @OptionsPerQuestion int = CAST(ref.fn_SettingDecimal('OptionsPerQuestion', 3) AS int);
    CREATE TABLE #Opt (Position tinyint, AnswerId int, NormalisedText nvarchar(200));
    INSERT #Opt (Position, AnswerId, NormalisedText)
    SELECT x.Position, qo.AnswerId, a.NormalisedText
    FROM #Chosen AS x
    JOIN content.QuestionOption AS qo ON qo.QuestionId = x.QuestionId
    JOIN content.Answer AS a ON a.AnswerId = qo.AnswerId;

    DECLARE @Pos tinyint = 1, @Need int, @QId int, @SubCategoryId int, @SubGroup nvarchar(150), @FirstWord nvarchar(100);
    WHILE @Pos <= @QuestionCount
    BEGIN
        SET @Need = @OptionsPerQuestion - (SELECT COUNT(*) FROM #Opt WHERE Position = @Pos);
        IF @Need > 0
        BEGIN
            SELECT @QId = q.QuestionId, @SubCategoryId = q.SubCategoryId, @SubGroup = sc.GroupName,
                   @FirstWord = LEFT(q.NormalisedText, CHARINDEX(N' ', q.NormalisedText + N' ') - 1)
            FROM #Chosen AS x JOIN content.Question AS q ON q.QuestionId = x.QuestionId
            LEFT JOIN ref.SubCategory AS sc ON sc.SubCategoryId = q.SubCategoryId
            WHERE x.Position = @Pos;

            INSERT #Opt (Position, AnswerId, NormalisedText)
            SELECT TOP (@Need) @Pos, c.AnswerId, c.NormalisedAnswer
            FROM (
                SELECT AnswerId = MIN(qa.AnswerId), qa.NormalisedAnswer,
                       Tier = MIN(CASE WHEN q2.SubCategoryId = @SubCategoryId THEN 0
                                       WHEN sc2.GroupName = @SubGroup THEN 1 ELSE 2 END),
                       SameStart = MAX(CASE WHEN LEFT(q2.NormalisedText, CHARINDEX(N' ', q2.NormalisedText + N' ') - 1) = @FirstWord
                                            THEN 1 ELSE 0 END)
                FROM content.Question AS q2
                JOIN content.vQuestionAnswer AS qa ON qa.QuestionId = q2.QuestionId
                LEFT JOIN ref.SubCategory AS sc2 ON sc2.SubCategoryId = q2.SubCategoryId
                WHERE q2.CategoryId = @CategoryId AND q2.QuestionId <> @QId AND q2.QuestionStatusId <> @QRejectedId
                  AND qa.NormalisedAnswer NOT IN (SELECT NormalisedText FROM #Opt WHERE Position = @Pos)
                GROUP BY qa.NormalisedAnswer) AS c
            ORDER BY c.Tier, c.SameStart DESC, NEWID();
        END;
        IF (SELECT COUNT(*) FROM #Opt WHERE Position = @Pos) < 2
        BEGIN
            ROLLBACK TRANSACTION;
            THROW 50107, N'Could not find enough wrong answers for a question: the category needs more questions.', 1;
        END;
        SET @Pos += 1;
    END;

    INSERT video.VideoQuestionOption (VideoId, Position, DisplayOrder, AnswerId)
    SELECT @VideoId, Position, ROW_NUMBER() OVER (PARTITION BY Position ORDER BY NEWID()), AnswerId
    FROM #Opt;

    /* Engagement copy: per copy type, prefer copy outside its cooldown, then least used, then random. */
    DECLARE @CopyCooldown int = ISNULL((SELECT CooldownDays FROM ref.fn_CooldownRule('ENGAGEMENT_COPY', @CategoryId)), 0);
    INSERT video.VideoCopy (VideoId, CopyTypeId, EngagementCopyId)
    SELECT @VideoId, ct.CopyTypeId, pick.EngagementCopyId
    FROM ref.CopyType AS ct
    CROSS APPLY (
        SELECT TOP (1) ec.EngagementCopyId
        FROM content.EngagementCopy AS ec
        OUTER APPLY (SELECT TimesUsed = COUNT(*),
                            InCooldown = MAX(CASE WHEN ABS(DATEDIFF(day, vu.UsageDate, @ScheduledFor)) < @CopyCooldown THEN 1 ELSE 0 END)
                     FROM video.VideoCopy AS vc JOIN video.vVideoUsage AS vu ON vu.VideoId = vc.VideoId
                     WHERE vc.EngagementCopyId = ec.EngagementCopyId) AS u
        WHERE ec.CopyTypeId = ct.CopyTypeId AND ec.IsActive = 1 AND (ec.CategoryId = @CategoryId OR ec.CategoryId IS NULL)
        ORDER BY ISNULL(u.InCooldown, 0), u.TimesUsed, NEWID()) AS pick;

    IF EXISTS (SELECT 1 FROM ref.CopyType AS ct WHERE ct.IsRequired = 1
               AND NOT EXISTS (SELECT 1 FROM video.VideoCopy AS vc WHERE vc.VideoId = @VideoId AND vc.CopyTypeId = ct.CopyTypeId))
    BEGIN
        ROLLBACK TRANSACTION;
        THROW 50106, N'No active engagement copy for a required copy type (HOOK / CLOSING_MESSAGE). Add rows to content.EngagementCopy.', 1;
    END;

    COMMIT TRANSACTION;

    IF @Silent = 0
        SELECT VideoId, OutputName, ScheduledFor, Category, Difficulty, Theme, QuestionIds
        FROM video.vVideoSummary WHERE VideoId = @VideoId;
END;
GO

/*
    Plans @VideosPerDay videos a day from @StartDate for @Days days, rotating through @CategoryCodes
    (comma-separated codes, NULL = every active category). A video that cannot be filled is reported and
    skipped; the rest are still planned. Returns one row per attempted video.
*/
CREATE OR ALTER PROCEDURE video.usp_PlanSchedule
    @StartDate               date,
    @Days                    int          = 1,
    @VideosPerDay            int          = 1,
    @QuestionCount           tinyint      = 3,
    @CategoryCodes           varchar(1000) = NULL,
    @DifficultyCode          varchar(20)  = NULL,
    @AllowOtherDifficulties  bit          = 1
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @Categories TABLE (Seq int IDENTITY(0,1), Code varchar(50));
    IF @CategoryCodes IS NULL
        INSERT @Categories (Code) SELECT Code FROM ref.Category WHERE IsActive = 1 ORDER BY CategoryId;
    ELSE
        INSERT @Categories (Code) SELECT LTRIM(RTRIM(value)) FROM STRING_SPLIT(@CategoryCodes, ',') WHERE LTRIM(RTRIM(value)) <> '';

    DECLARE @CategoryTotal int = (SELECT COUNT(*) FROM @Categories);
    IF @CategoryTotal = 0 THROW 50110, N'No categories to plan.', 1;

    DECLARE @Results TABLE (Seq int, ScheduledFor date, CategoryCode varchar(50), VideoId int, OutputName varchar(100), Error nvarchar(2000));
    DECLARE @i int = 0, @Total int = @Days * @VideosPerDay, @Date date, @Code varchar(50), @NewId int;

    WHILE @i < @Total
    BEGIN
        SET @Date = DATEADD(day, @i / @VideosPerDay, @StartDate);
        SET @Code = (SELECT Code FROM @Categories WHERE Seq = @i % @CategoryTotal);
        SET @NewId = NULL;
        BEGIN TRY
            EXEC video.usp_PlanVideo @CategoryCode = @Code, @QuestionCount = @QuestionCount, @ScheduledFor = @Date,
                 @DifficultyCode = @DifficultyCode, @AllowOtherDifficulties = @AllowOtherDifficulties,
                 @Silent = 1, @VideoId = @NewId OUTPUT;
            INSERT @Results SELECT @i + 1, @Date, @Code, @NewId, (SELECT OutputName FROM video.Video WHERE VideoId = @NewId), NULL;
        END TRY
        BEGIN CATCH
            IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
            INSERT @Results VALUES (@i + 1, @Date, @Code, NULL, NULL, ERROR_MESSAGE());
        END CATCH;
        SET @i += 1;
    END;

    SELECT * FROM @Results ORDER BY Seq;
END;
GO

/* The renderer's QuizVideo JSON for one video. Placeholders {category}, {categoryLower} and {count} are filled in. */
CREATE OR ALTER PROCEDURE video.usp_GetVideoJson
    @VideoId     int          = NULL,
    @OutputName  varchar(100) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    IF @VideoId IS NULL SET @VideoId = (SELECT VideoId FROM video.Video WHERE OutputName = @OutputName);
    IF NOT EXISTS (SELECT 1 FROM video.Video WHERE VideoId = @VideoId) THROW 50120, N'Video not found.', 1;

    DECLARE @Category nvarchar(100), @Count tinyint;
    SELECT @Category = c.Name, @Count = v.QuestionCount
    FROM video.Video AS v JOIN ref.Category AS c ON c.CategoryId = v.CategoryId WHERE v.VideoId = @VideoId;

    DECLARE @Copy TABLE (Code varchar(30) PRIMARY KEY, CopyText nvarchar(400));
    INSERT @Copy
    SELECT ct.Code, REPLACE(REPLACE(REPLACE(ec.CopyText, N'{categoryLower}', LOWER(@Category)), N'{category}', @Category),
                            N'{count}', CAST(@Count AS nvarchar(3)))
    FROM video.VideoCopy AS vc
    JOIN ref.CopyType AS ct ON ct.CopyTypeId = vc.CopyTypeId
    JOIN content.EngagementCopy AS ec ON ec.EngagementCopyId = vc.EngagementCopyId
    WHERE vc.VideoId = @VideoId;

    SELECT
        v.VideoId,
        v.OutputName,
        ThemeCode = t.Code,
        v.ScheduledFor,
        QuizJson = (
            SELECT
                id         = v.OutputName,
                category   = c.Name,
                difficulty = d.Name,
                theme      = t.Code,
                [intro.hook]               = (SELECT CopyText FROM @Copy WHERE Code = 'HOOK'),
                [intro.subHook]            = (SELECT CopyText FROM @Copy WHERE Code = 'SUB_HOOK'),
                questions = JSON_QUERY((
                    SELECT
                        question      = q.QuestionText,
                        options       = JSON_QUERY((
                                            SELECT N'[' + STRING_AGG(N'"' + STRING_ESCAPE(a.AnswerText, 'json') + N'"', N',')
                                                          WITHIN GROUP (ORDER BY o.DisplayOrder) + N']'
                                            FROM video.VideoQuestionOption AS o JOIN content.Answer AS a ON a.AnswerId = o.AnswerId
                                            WHERE o.VideoId = vq.VideoId AND o.Position = vq.Position)),
                        correctAnswer = qa.AnswerText,
                        explanation   = q.Explanation,
                        funFact       = f.FactText
                    FROM video.VideoQuestion AS vq
                    JOIN content.Question AS q ON q.QuestionId = vq.QuestionId
                    JOIN content.vQuestionAnswer AS qa ON qa.QuestionId = vq.QuestionId
                    LEFT JOIN content.FunFact AS f ON f.FunFactId = vq.FunFactId
                    WHERE vq.VideoId = v.VideoId
                    ORDER BY vq.Position
                    FOR JSON PATH)),
                [outro.closingMessage]     = (SELECT CopyText FROM @Copy WHERE Code = 'CLOSING_MESSAGE'),
                [outro.closingSubMessage]  = (SELECT CopyText FROM @Copy WHERE Code = 'CLOSING_SUB_MESSAGE'),
                [outro.callToAction]       = (SELECT CopyText FROM @Copy WHERE Code = 'CALL_TO_ACTION')
            FOR JSON PATH, WITHOUT_ARRAY_WRAPPER)
    FROM video.Video AS v
    JOIN ref.Category AS c ON c.CategoryId = v.CategoryId
    JOIN ref.Difficulty AS d ON d.DifficultyId = v.DifficultyId
    JOIN ref.Theme AS t ON t.ThemeId = v.ThemeId
    WHERE v.VideoId = @VideoId;
END;
GO

/* Rendered / Failed / Cancelled / Planned. Cancelling a video frees its questions and copy for reuse. */
CREATE OR ALTER PROCEDURE video.usp_SetVideoStatus
    @OutputName       varchar(100),
    @StatusCode       varchar(20),
    @OutputPath       nvarchar(1000) = NULL,
    @DurationSeconds  decimal(7,2)   = NULL,
    @Notes            nvarchar(1000) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @StatusId tinyint = (SELECT VideoStatusId FROM ref.VideoStatus WHERE Code = @StatusCode);
    IF @StatusId IS NULL OR @StatusCode = 'Published'
        THROW 50130, N'@StatusCode must be Planned, Rendered, Failed or Cancelled (use usp_RecordPublication for Published).', 1;

    IF @StatusCode = 'Cancelled' AND EXISTS (SELECT 1 FROM video.Publication AS p JOIN video.Video AS v ON v.VideoId = p.VideoId
                                             WHERE v.OutputName = @OutputName)
        THROW 50131, N'This video has been published and cannot be cancelled.', 1;

    UPDATE video.Video
    SET VideoStatusId   = @StatusId,
        StatusChangedAt = SYSUTCDATETIME(),
        RenderedAt      = CASE WHEN @StatusCode = 'Rendered' THEN SYSUTCDATETIME() ELSE RenderedAt END,
        OutputPath      = COALESCE(@OutputPath, OutputPath),
        DurationSeconds = COALESCE(@DurationSeconds, DurationSeconds),
        Notes           = COALESCE(@Notes, Notes)
    WHERE OutputName = @OutputName;

    IF @@ROWCOUNT = 0 THROW 50132, N'Video not found.', 1;
END;
GO

CREATE OR ALTER PROCEDURE video.usp_RecordPublication
    @OutputName      varchar(100),
    @PlatformCode    varchar(30),
    @PublishedAt     datetime2(0)   = NULL,   -- defaults to now (UTC)
    @PostUrl         nvarchar(1000) = NULL,
    @ExternalPostId  nvarchar(200)  = NULL
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    DECLARE @VideoId int = (SELECT VideoId FROM video.Video WHERE OutputName = @OutputName),
            @PlatformId tinyint = (SELECT PlatformId FROM ref.Platform WHERE Code = @PlatformCode);
    IF @VideoId IS NULL THROW 50140, N'Video not found.', 1;
    IF @PlatformId IS NULL THROW 50141, N'Unknown platform (see ref.Platform).', 1;

    BEGIN TRANSACTION;
    MERGE video.Publication AS t
    USING (SELECT @VideoId AS VideoId, @PlatformId AS PlatformId) AS s
       ON t.VideoId = s.VideoId AND t.PlatformId = s.PlatformId
    WHEN MATCHED THEN UPDATE SET PublishedAt = COALESCE(@PublishedAt, t.PublishedAt),
                                 PostUrl = COALESCE(@PostUrl, t.PostUrl), ExternalPostId = COALESCE(@ExternalPostId, t.ExternalPostId)
    WHEN NOT MATCHED THEN INSERT (VideoId, PlatformId, PublishedAt, PostUrl, ExternalPostId)
         VALUES (@VideoId, @PlatformId, COALESCE(@PublishedAt, SYSUTCDATETIME()), @PostUrl, @ExternalPostId);

    UPDATE video.Video
    SET VideoStatusId = (SELECT VideoStatusId FROM ref.VideoStatus WHERE Code = 'Published'), StatusChangedAt = SYSUTCDATETIME()
    WHERE VideoId = @VideoId;
    COMMIT TRANSACTION;
END;
GO
