/*
    QuizBlitz question database - 04 Content tables

    Question            One multiple-choice question with its explanation.
    Answer              Each distinct answer text, stored once and shared by every question that offers it.
    QuestionOption      The options a question offers (1-4), exactly one of them correct. Questions with fewer
                        options than a video needs get extra wrong answers picked when the video is planned.
    FunFact             Optional fun facts for a question (0..n; one is picked per video).
    QuestionToken       Significant words of each question, used for near-duplicate detection.
    QuestionSimilarity  Pairs of questions that look alike, and the review decision for each pair.
    EngagementCopy      Hooks, sub-hooks, closing lines and calls to action, optionally per category.
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO


IF OBJECT_ID(N'content.Question', N'U') IS NULL
CREATE TABLE content.Question
(
    QuestionId        int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Question PRIMARY KEY,
    CategoryId        int            NOT NULL CONSTRAINT FK_Question_Category REFERENCES ref.Category (CategoryId),
    SubCategoryId     int            NULL CONSTRAINT FK_Question_SubCategory REFERENCES ref.SubCategory (SubCategoryId),
    DifficultyId      tinyint        NOT NULL CONSTRAINT FK_Question_Difficulty REFERENCES ref.Difficulty (DifficultyId),
    QuestionTypeId    int            NULL CONSTRAINT FK_Question_QuestionType REFERENCES ref.QuestionType (QuestionTypeId),
    QuestionStatusId  tinyint        NOT NULL CONSTRAINT FK_Question_Status REFERENCES ref.QuestionStatus (QuestionStatusId),
    IsTrap            bit            NULL,      -- designed to catch people out; NULL = the file didn't say
    QuestionText      nvarchar(500)  NOT NULL,
    Explanation       nvarchar(1000) NULL,       -- optional: without it the reveal screen shows just the answer
    -- Normalised form (lower case, no punctuation/accents, single spaces) used for duplicate checks
    NormalisedText    nvarchar(500)  NOT NULL,
    QuestionHash      AS CAST(HASHBYTES('SHA2_256', NormalisedText) AS binary(32)) PERSISTED,
    -- Hash of normalised question + normalised correct answer: an identical question is never stored twice
    DedupHash         binary(32)     NOT NULL,
    -- Hash of the significant words (sorted) + correct answer: catches rewordings that only differ in filler words,
    -- e.g. "Which figure is the god of war in Roman mythology?" = "Who is the Roman god of war?"
    TokenHash         binary(32)     NULL,
    SourceBatchId     int            NULL CONSTRAINT FK_Question_Batch REFERENCES ingest.Batch (BatchId),
    SourceRowNumber   int            NULL,
    SourceRef         nvarchar(50)   NULL,
    CreatedAt         datetime2(0)   NOT NULL CONSTRAINT DF_Question_CreatedAt DEFAULT (SYSUTCDATETIME()),
    UpdatedAt         datetime2(0)   NOT NULL CONSTRAINT DF_Question_UpdatedAt DEFAULT (SYSUTCDATETIME()),
    Notes             nvarchar(500)  NULL,
    CONSTRAINT CK_Question_Text CHECK (LEN(QuestionText) > 0)
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'UX_Question_DedupHash')
    CREATE UNIQUE INDEX UX_Question_DedupHash ON content.Question (DedupHash);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Question_QuestionHash')
    CREATE INDEX IX_Question_QuestionHash ON content.Question (QuestionHash);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Question_TokenHash')
    CREATE INDEX IX_Question_TokenHash ON content.Question (TokenHash);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Question_Category_Difficulty')
    CREATE INDEX IX_Question_Category_Difficulty ON content.Question (CategoryId, DifficultyId, QuestionStatusId);
GO

/* Case-sensitive so "paris" and "Paris" keep their own spelling on screen. */
IF OBJECT_ID(N'content.Answer', N'U') IS NULL
CREATE TABLE content.Answer
(
    AnswerId        int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Answer PRIMARY KEY,
    AnswerText      nvarchar(200) COLLATE Latin1_General_100_CS_AS NOT NULL CONSTRAINT UQ_Answer_Text UNIQUE,
    NormalisedText  nvarchar(200) NOT NULL,
    CreatedAt       datetime2(0)  NOT NULL CONSTRAINT DF_Answer_CreatedAt DEFAULT (SYSUTCDATETIME())
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Answer_NormalisedText')
    CREATE INDEX IX_Answer_NormalisedText ON content.Answer (NormalisedText);
GO

IF OBJECT_ID(N'content.QuestionOption', N'U') IS NULL
CREATE TABLE content.QuestionOption
(
    QuestionId  int      NOT NULL CONSTRAINT FK_QuestionOption_Question REFERENCES content.Question (QuestionId),
    AnswerId    int      NOT NULL CONSTRAINT FK_QuestionOption_Answer REFERENCES content.Answer (AnswerId),
    IsCorrect   bit      NOT NULL,
    SortOrder   tinyint  NOT NULL,   -- order in the source file; videos shuffle it
    CONSTRAINT PK_QuestionOption PRIMARY KEY (QuestionId, AnswerId),
    CONSTRAINT UQ_QuestionOption_Sort UNIQUE (QuestionId, SortOrder)
);
GO
/* Exactly one correct option per question (at most one enforced here; at least one by the ingestion procedure). */
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'UX_QuestionOption_OneCorrect')
    CREATE UNIQUE INDEX UX_QuestionOption_OneCorrect ON content.QuestionOption (QuestionId) WHERE IsCorrect = 1;
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_QuestionOption_Answer')
    CREATE INDEX IX_QuestionOption_Answer ON content.QuestionOption (AnswerId) INCLUDE (IsCorrect);
GO

IF OBJECT_ID(N'content.FunFact', N'U') IS NULL
CREATE TABLE content.FunFact
(
    FunFactId   int IDENTITY(1,1) NOT NULL CONSTRAINT PK_FunFact PRIMARY KEY,
    QuestionId  int           NOT NULL CONSTRAINT FK_FunFact_Question REFERENCES content.Question (QuestionId),
    FactText    nvarchar(500) NOT NULL,
    IsActive    bit           NOT NULL CONSTRAINT DF_FunFact_IsActive DEFAULT (1),
    CreatedAt   datetime2(0)  NOT NULL CONSTRAINT DF_FunFact_CreatedAt DEFAULT (SYSUTCDATETIME())
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_FunFact_Question')
    CREATE INDEX IX_FunFact_Question ON content.FunFact (QuestionId) INCLUDE (IsActive);
GO

IF OBJECT_ID(N'content.QuestionToken', N'U') IS NULL
CREATE TABLE content.QuestionToken
(
    QuestionId  int          NOT NULL CONSTRAINT FK_QuestionToken_Question REFERENCES content.Question (QuestionId),
    Token       nvarchar(50) NOT NULL,
    CONSTRAINT PK_QuestionToken PRIMARY KEY (QuestionId, Token)
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_QuestionToken_Token')
    CREATE INDEX IX_QuestionToken_Token ON content.QuestionToken (Token, QuestionId);
GO

/*
    QuestionId is always the newer question; SimilarQuestionId the one it resembles.
    Pending   - the newer question is held back (status PendingReview) until a person decides.
    Duplicate - the newer question was rejected.
    Distinct  - both questions are fine and unrelated.
    Related   - both are fine but too close to appear near each other: they share a cooldown.
*/
IF OBJECT_ID(N'content.QuestionSimilarity', N'U') IS NULL
CREATE TABLE content.QuestionSimilarity
(
    QuestionId          int           NOT NULL CONSTRAINT FK_QuestionSimilarity_Question REFERENCES content.Question (QuestionId),
    SimilarQuestionId   int           NOT NULL CONSTRAINT FK_QuestionSimilarity_Similar REFERENCES content.Question (QuestionId),
    Score               decimal(5,4)  NOT NULL,
    MatchReason         varchar(30)   NOT NULL,
    SimilarityStatusId  tinyint       NOT NULL CONSTRAINT FK_QuestionSimilarity_Status REFERENCES ref.SimilarityStatus (SimilarityStatusId),
    DetectedBatchId     int           NULL CONSTRAINT FK_QuestionSimilarity_Batch REFERENCES ingest.Batch (BatchId),
    DetectedAt          datetime2(0)  NOT NULL CONSTRAINT DF_QuestionSimilarity_DetectedAt DEFAULT (SYSUTCDATETIME()),
    ReviewedAt          datetime2(0)  NULL,
    ReviewedBy          nvarchar(128) NULL,
    ReviewNotes         nvarchar(500) NULL,
    CONSTRAINT PK_QuestionSimilarity PRIMARY KEY (QuestionId, SimilarQuestionId),
    CONSTRAINT CK_QuestionSimilarity_Order CHECK (QuestionId > SimilarQuestionId)
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_QuestionSimilarity_Similar')
    CREATE INDEX IX_QuestionSimilarity_Similar ON content.QuestionSimilarity (SimilarQuestionId, SimilarityStatusId);
GO

/* Text may contain {category}, {categoryLower} and {count}; they are filled in per video. */
IF OBJECT_ID(N'content.EngagementCopy', N'U') IS NULL
CREATE TABLE content.EngagementCopy
(
    EngagementCopyId  int IDENTITY(1,1) NOT NULL CONSTRAINT PK_EngagementCopy PRIMARY KEY,
    CopyTypeId        tinyint       NOT NULL CONSTRAINT FK_EngagementCopy_Type REFERENCES ref.CopyType (CopyTypeId),
    CategoryId        int           NULL CONSTRAINT FK_EngagementCopy_Category REFERENCES ref.Category (CategoryId),  -- NULL = any category
    CopyText          nvarchar(200) NOT NULL,
    IsActive          bit           NOT NULL CONSTRAINT DF_EngagementCopy_IsActive DEFAULT (1),
    CreatedAt         datetime2(0)  NOT NULL CONSTRAINT DF_EngagementCopy_CreatedAt DEFAULT (SYSUTCDATETIME())
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'UX_EngagementCopy')
    CREATE UNIQUE INDEX UX_EngagementCopy ON content.EngagementCopy (CopyTypeId, CategoryId, CopyText);
GO

/*
    Fact checks: every check of a question against a reference source (or by hand) is kept here, newest last.
    content.Question holds the current result (FactCheckStatusId, FactCheckedAt, FactCheckSource, LastFactCheckId).
    Context: bank (npm run factcheck), build (re-check while exporting a quiz set), manual (review decision).
*/
IF OBJECT_ID(N'content.FactCheck', N'U') IS NULL
CREATE TABLE content.FactCheck
(
    FactCheckId        int IDENTITY(1,1) NOT NULL CONSTRAINT PK_FactCheck PRIMARY KEY,
    QuestionId         int            NOT NULL CONSTRAINT FK_FactCheck_Question REFERENCES content.Question (QuestionId),
    FactCheckStatusId  tinyint        NOT NULL CONSTRAINT FK_FactCheck_Status REFERENCES ref.FactCheckStatus (FactCheckStatusId),
    CheckedAt          datetime2(0)   NOT NULL CONSTRAINT DF_FactCheck_CheckedAt DEFAULT (SYSUTCDATETIME()),
    CheckedBy          nvarchar(128)  NOT NULL CONSTRAINT DF_FactCheck_CheckedBy DEFAULT (N'auto'),
    Context            varchar(10)    NOT NULL,
    VideoId            int            NULL,       -- the video being built, for Context = build
    Checker            varchar(50)    NULL,       -- which rule matched, e.g. wikidata:author
    Source             nvarchar(100)  NULL,       -- e.g. Wikidata, MusicBrainz, Local calculation, Manual review
    SourceUrl          nvarchar(1000) NULL,
    CheckedAnswer      nvarchar(200)  NULL,       -- the correct answer as stored when checked
    SourceSays         nvarchar(500)  NULL,       -- what the source gives as the answer
    Detail             nvarchar(1000) NULL,
    IsTimeSensitive    bit            NOT NULL CONSTRAINT DF_FactCheck_TimeSensitive DEFAULT (0),
    Applied            bit            NOT NULL CONSTRAINT DF_FactCheck_Applied DEFAULT (1),  -- 0 = logged only (source down, or a manual decision stands)
    CONSTRAINT CK_FactCheck_Context CHECK (Context IN ('bank', 'build', 'manual'))
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_FactCheck_Question')
    CREATE INDEX IX_FactCheck_Question ON content.FactCheck (QuestionId, CheckedAt);
GO

/* Current fact-check state on the question itself. */
IF COL_LENGTH(N'content.Question', N'FactCheckStatusId') IS NULL
    ALTER TABLE content.Question ADD
        FactCheckStatusId      tinyint       NULL CONSTRAINT FK_Question_FactCheckStatus REFERENCES ref.FactCheckStatus (FactCheckStatusId),  -- NULL = never checked
        FactCheckedAt          datetime2(0)  NULL,
        FactCheckSource        nvarchar(100) NULL,
        LastFactCheckId        int           NULL CONSTRAINT FK_Question_LastFactCheck REFERENCES content.FactCheck (FactCheckId),
        IsTimeSensitive        bit           NULL,   -- set by the checks: the answer can change over time ("current", "record", "has won")
        TimeSensitiveOverride  bit           NULL,   -- set by hand to overrule IsTimeSensitive
        ManualVerifiedUntil    datetime2(0)  NULL;   -- a person confirmed it: automatic disagreements are logged but not applied until then
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Question_FactCheck')
    CREATE INDEX IX_Question_FactCheck ON content.Question (FactCheckStatusId, FactCheckedAt);
GO

/* Links from the ingestion log to the questions it created or matched (added here because Question is created after the ingest tables). */
IF OBJECT_ID(N'ingest.FK_StagingQuestion_Question', N'F') IS NULL
    ALTER TABLE ingest.StagingQuestion ADD CONSTRAINT FK_StagingQuestion_Question
        FOREIGN KEY (QuestionId) REFERENCES content.Question (QuestionId);
GO
IF OBJECT_ID(N'ingest.FK_StagingQuestion_Matched', N'F') IS NULL
    ALTER TABLE ingest.StagingQuestion ADD CONSTRAINT FK_StagingQuestion_Matched
        FOREIGN KEY (MatchedQuestionId) REFERENCES content.Question (QuestionId);
GO
