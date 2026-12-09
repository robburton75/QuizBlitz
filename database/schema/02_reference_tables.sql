/*
    QuizBlitz question database - 02 Reference tables

    Small lookup tables. Codes are stable identifiers used by scripts; Names are what appears on screen.
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO


/* Themes: one row per theme JSON file in /themes (Code = file name without .json). */
IF OBJECT_ID(N'ref.Theme', N'U') IS NULL
CREATE TABLE ref.Theme
(
    ThemeId     int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Theme PRIMARY KEY,
    Code        varchar(50)   NOT NULL CONSTRAINT UQ_Theme_Code UNIQUE,
    Name        nvarchar(100) NOT NULL,
    IsActive    bit           NOT NULL CONSTRAINT DF_Theme_IsActive DEFAULT (1),
    CreatedAt   datetime2(0)  NOT NULL CONSTRAINT DF_Theme_CreatedAt DEFAULT (SYSUTCDATETIME())
);
GO

/* Categories, e.g. Geography. DefaultThemeId picks the theme when a video does not name one. */
IF OBJECT_ID(N'ref.Category', N'U') IS NULL
CREATE TABLE ref.Category
(
    CategoryId      int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Category PRIMARY KEY,
    Code            varchar(50)   NOT NULL CONSTRAINT UQ_Category_Code UNIQUE,
    Name            nvarchar(100) NOT NULL CONSTRAINT UQ_Category_Name UNIQUE,
    DefaultThemeId  int           NULL CONSTRAINT FK_Category_Theme REFERENCES ref.Theme (ThemeId),
    IsActive        bit           NOT NULL CONSTRAINT DF_Category_IsActive DEFAULT (1),
    CreatedAt       datetime2(0)  NOT NULL CONSTRAINT DF_Category_CreatedAt DEFAULT (SYSUTCDATETIME())
);
GO

/* Other spellings of a category that may appear in question files, e.g. "Sports" -> Sport, "GK" -> General Knowledge. */
IF OBJECT_ID(N'ref.CategoryAlias', N'U') IS NULL
CREATE TABLE ref.CategoryAlias
(
    Alias       nvarchar(100) NOT NULL CONSTRAINT PK_CategoryAlias PRIMARY KEY,
    CategoryId  int           NOT NULL CONSTRAINT FK_CategoryAlias_Category REFERENCES ref.Category (CategoryId)
);
GO

/* Sub-categories, e.g. "Egyptian Mythology - Roles". Created automatically by imports. GroupName is the part
   before " - " ("Egyptian Mythology") and is used to pick believable wrong answers. */
IF OBJECT_ID(N'ref.SubCategory', N'U') IS NULL
CREATE TABLE ref.SubCategory
(
    SubCategoryId  int IDENTITY(1,1) NOT NULL CONSTRAINT PK_SubCategory PRIMARY KEY,
    CategoryId     int           NOT NULL CONSTRAINT FK_SubCategory_Category REFERENCES ref.Category (CategoryId),
    Name           nvarchar(150) NOT NULL,
    GroupName      AS CAST(CASE WHEN CHARINDEX(N' - ', Name) > 0 THEN LEFT(Name, CHARINDEX(N' - ', Name) - 1) ELSE Name END AS nvarchar(150)) PERSISTED,
    CreatedAt      datetime2(0)  NOT NULL CONSTRAINT DF_SubCategory_CreatedAt DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT UQ_SubCategory UNIQUE (CategoryId, Name)
);
GO

/* Question styles from the files, e.g. "direct". Created automatically by imports. */
IF OBJECT_ID(N'ref.QuestionType', N'U') IS NULL
CREATE TABLE ref.QuestionType
(
    QuestionTypeId  int IDENTITY(1,1) NOT NULL CONSTRAINT PK_QuestionType PRIMARY KEY,
    Code            nvarchar(50) NOT NULL CONSTRAINT UQ_QuestionType_Code UNIQUE
);
GO

IF OBJECT_ID(N'ref.Difficulty', N'U') IS NULL
CREATE TABLE ref.Difficulty
(
    DifficultyId  tinyint       NOT NULL CONSTRAINT PK_Difficulty PRIMARY KEY,
    Code          varchar(20)   NOT NULL CONSTRAINT UQ_Difficulty_Code UNIQUE,
    Name          nvarchar(50)  NOT NULL,
    SortOrder     tinyint       NOT NULL
);
GO

/* Other spellings of a difficulty that may appear in question files, e.g. "Very Hard" -> Expert. */
IF OBJECT_ID(N'ref.DifficultyAlias', N'U') IS NULL
CREATE TABLE ref.DifficultyAlias
(
    Alias         nvarchar(50)  NOT NULL CONSTRAINT PK_DifficultyAlias PRIMARY KEY,
    DifficultyId  tinyint       NOT NULL CONSTRAINT FK_DifficultyAlias_Difficulty REFERENCES ref.Difficulty (DifficultyId)
);
GO

/* Lifecycle of a question in the bank. */
IF OBJECT_ID(N'ref.QuestionStatus', N'U') IS NULL
CREATE TABLE ref.QuestionStatus
(
    QuestionStatusId  tinyint       NOT NULL CONSTRAINT PK_QuestionStatus PRIMARY KEY,
    Code              varchar(20)   NOT NULL CONSTRAINT UQ_QuestionStatus_Code UNIQUE,
    Description       nvarchar(200) NOT NULL,
    IsSelectable      bit           NOT NULL   -- may be used in new videos
);
GO

/* Outcome of an automatic or manual fact check (see 11_factcheck.sql). BlocksUse = keep out of new videos;
   InReviewQueue = listed in content.vFactCheckQueue. */
IF OBJECT_ID(N'ref.FactCheckStatus', N'U') IS NULL
CREATE TABLE ref.FactCheckStatus
(
    FactCheckStatusId  tinyint       NOT NULL CONSTRAINT PK_FactCheckStatus PRIMARY KEY,
    Code               varchar(20)   NOT NULL CONSTRAINT UQ_FactCheckStatus_Code UNIQUE,
    Description        nvarchar(300) NOT NULL,
    BlocksUse          bit           NOT NULL,
    InReviewQueue      bit           NOT NULL
);
GO

/* Kinds of engagement copy: hook, sub-hook, closing message, closing sub-message, call to action. */
IF OBJECT_ID(N'ref.CopyType', N'U') IS NULL
CREATE TABLE ref.CopyType
(
    CopyTypeId  tinyint       NOT NULL CONSTRAINT PK_CopyType PRIMARY KEY,
    Code        varchar(30)   NOT NULL CONSTRAINT UQ_CopyType_Code UNIQUE,
    Name        nvarchar(50)  NOT NULL,
    IsRequired  bit           NOT NULL  -- the renderer needs one of these in every video
);
GO

IF OBJECT_ID(N'ref.VideoStatus', N'U') IS NULL
CREATE TABLE ref.VideoStatus
(
    VideoStatusId   tinyint       NOT NULL CONSTRAINT PK_VideoStatus PRIMARY KEY,
    Code            varchar(20)   NOT NULL CONSTRAINT UQ_VideoStatus_Code UNIQUE,
    Description     nvarchar(200) NOT NULL,
    HoldsContent    bit           NOT NULL  -- counts towards usage and cooldowns
);
GO

IF OBJECT_ID(N'ref.Platform', N'U') IS NULL
CREATE TABLE ref.Platform
(
    PlatformId  tinyint       NOT NULL CONSTRAINT PK_Platform PRIMARY KEY,
    Code        varchar(30)   NOT NULL CONSTRAINT UQ_Platform_Code UNIQUE,
    Name        nvarchar(50)  NOT NULL
);
GO

/* What happened to each row of an ingested file. */
IF OBJECT_ID(N'ref.IngestOutcome', N'U') IS NULL
CREATE TABLE ref.IngestOutcome
(
    IngestOutcomeId  tinyint       NOT NULL CONSTRAINT PK_IngestOutcome PRIMARY KEY,
    Code             varchar(30)   NOT NULL CONSTRAINT UQ_IngestOutcome_Code UNIQUE,
    Description      nvarchar(200) NOT NULL
);
GO

IF OBJECT_ID(N'ref.BatchStatus', N'U') IS NULL
CREATE TABLE ref.BatchStatus
(
    BatchStatusId  tinyint       NOT NULL CONSTRAINT PK_BatchStatus PRIMARY KEY,
    Code           varchar(20)   NOT NULL CONSTRAINT UQ_BatchStatus_Code UNIQUE,
    Description    nvarchar(200) NOT NULL
);
GO

/* Review decisions for a pair of similar questions. */
IF OBJECT_ID(N'ref.SimilarityStatus', N'U') IS NULL
CREATE TABLE ref.SimilarityStatus
(
    SimilarityStatusId  tinyint       NOT NULL CONSTRAINT PK_SimilarityStatus PRIMARY KEY,
    Code                varchar(20)   NOT NULL CONSTRAINT UQ_SimilarityStatus_Code UNIQUE,
    Description         nvarchar(200) NOT NULL
);
GO

/* What a cooldown rule applies to. */
IF OBJECT_ID(N'ref.CooldownScope', N'U') IS NULL
CREATE TABLE ref.CooldownScope
(
    CooldownScopeId  tinyint       NOT NULL CONSTRAINT PK_CooldownScope PRIMARY KEY,
    Code             varchar(30)   NOT NULL CONSTRAINT UQ_CooldownScope_Code UNIQUE,
    Description      nvarchar(200) NOT NULL
);
GO

/*
    Cooldown rules. A rule with CategoryId NULL is the default; a category-specific rule overrides it.
    CooldownDays: an item cannot be used in a video scheduled within this many days (either side) of
                  another video that uses it.
    MaxUses:      optional lifetime cap; NULL = unlimited.
*/
IF OBJECT_ID(N'ref.CooldownRule', N'U') IS NULL
CREATE TABLE ref.CooldownRule
(
    CooldownRuleId   int IDENTITY(1,1) NOT NULL CONSTRAINT PK_CooldownRule PRIMARY KEY,
    CooldownScopeId  tinyint  NOT NULL CONSTRAINT FK_CooldownRule_Scope REFERENCES ref.CooldownScope (CooldownScopeId),
    CategoryId       int      NULL CONSTRAINT FK_CooldownRule_Category REFERENCES ref.Category (CategoryId),
    CooldownDays     int      NOT NULL CONSTRAINT CK_CooldownRule_Days CHECK (CooldownDays >= 0),
    MaxUses          int      NULL CONSTRAINT CK_CooldownRule_MaxUses CHECK (MaxUses IS NULL OR MaxUses > 0),
    Notes            nvarchar(200) NULL
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'UX_CooldownRule_Scope_Category')
    CREATE UNIQUE INDEX UX_CooldownRule_Scope_Category ON ref.CooldownRule (CooldownScopeId, CategoryId);
GO

/* Words ignored when comparing questions for near-duplicates. */
IF OBJECT_ID(N'ref.StopWord', N'U') IS NULL
CREATE TABLE ref.StopWord
(
    Word  nvarchar(50) NOT NULL CONSTRAINT PK_StopWord PRIMARY KEY
);
GO

/* Tunable settings (thresholds etc.). */
IF OBJECT_ID(N'ref.Setting', N'U') IS NULL
CREATE TABLE ref.Setting
(
    SettingKey    varchar(50)   NOT NULL CONSTRAINT PK_Setting PRIMARY KEY,
    SettingValue  nvarchar(200) NOT NULL,
    Description   nvarchar(400) NOT NULL
);
GO
