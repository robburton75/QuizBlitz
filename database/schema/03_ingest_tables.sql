/*
    QuizBlitz question database - 03 Ingestion tables

    SourceFile       One row per distinct file content (SHA-256). Re-importing an unchanged file is detected.
    Batch            One row per import run of a file.
    StagingQuestion  Every question read from a file, with the outcome of the import (kept as an audit log).
    StagingOption    The answer options of each staged question.
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO


IF OBJECT_ID(N'ingest.SourceFile', N'U') IS NULL
CREATE TABLE ingest.SourceFile
(
    SourceFileId   int IDENTITY(1,1) NOT NULL CONSTRAINT PK_SourceFile PRIMARY KEY,
    FileName       nvarchar(260) NOT NULL,
    FilePath       nvarchar(1000) NULL,
    FileHash       binary(32)    NOT NULL CONSTRAINT UQ_SourceFile_FileHash UNIQUE,   -- SHA-256 of the file bytes
    FileSizeBytes  bigint        NULL,
    FirstSeenAt    datetime2(0)  NOT NULL CONSTRAINT DF_SourceFile_FirstSeenAt DEFAULT (SYSUTCDATETIME())
);
GO

IF OBJECT_ID(N'ingest.Batch', N'U') IS NULL
CREATE TABLE ingest.Batch
(
    BatchId        int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Batch PRIMARY KEY,
    SourceFileId   int           NOT NULL CONSTRAINT FK_Batch_SourceFile REFERENCES ingest.SourceFile (SourceFileId),
    BatchStatusId  tinyint       NOT NULL CONSTRAINT FK_Batch_Status REFERENCES ref.BatchStatus (BatchStatusId),
    ParserName     varchar(50)   NOT NULL,
    ParserVersion  varchar(20)   NOT NULL,
    StartedAt      datetime2(0)  NOT NULL CONSTRAINT DF_Batch_StartedAt DEFAULT (SYSUTCDATETIME()),
    CompletedAt    datetime2(0)  NULL,
    RunBy          nvarchar(128) NOT NULL CONSTRAINT DF_Batch_RunBy DEFAULT (SUSER_SNAME()),
    RowsRead       int           NOT NULL CONSTRAINT DF_Batch_RowsRead DEFAULT (0),
    RowsInserted   int           NOT NULL CONSTRAINT DF_Batch_RowsInserted DEFAULT (0),
    RowsForReview  int           NOT NULL CONSTRAINT DF_Batch_RowsForReview DEFAULT (0),
    RowsDuplicate  int           NOT NULL CONSTRAINT DF_Batch_RowsDuplicate DEFAULT (0),
    RowsInvalid    int           NOT NULL CONSTRAINT DF_Batch_RowsInvalid DEFAULT (0),
    ErrorMessage   nvarchar(4000) NULL
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Batch_SourceFile')
    CREATE INDEX IX_Batch_SourceFile ON ingest.Batch (SourceFileId, BatchStatusId);
GO

IF OBJECT_ID(N'ingest.StagingQuestion', N'U') IS NULL
CREATE TABLE ingest.StagingQuestion
(
    StagingQuestionId   int IDENTITY(1,1) NOT NULL CONSTRAINT PK_StagingQuestion PRIMARY KEY,
    BatchId             int            NOT NULL CONSTRAINT FK_StagingQuestion_Batch REFERENCES ingest.Batch (BatchId),
    RowNumber           int            NOT NULL,   -- order of the question in the file (1-based)
    SourceLine          int            NULL,       -- line number where the question starts
    -- Raw values as read from the file
    SourceRef           nvarchar(50)   NULL,       -- the file's own id for the row, if it has one
    CategoryText        nvarchar(100)  NULL,
    SubCategoryText     nvarchar(150)  NULL,
    DifficultyText      nvarchar(50)   NULL,
    QuestionTypeText    nvarchar(50)   NULL,
    IsTrap              bit            NULL,
    QuestionText        nvarchar(500)  NULL,
    CorrectAnswerText   nvarchar(200)  NULL,
    Explanation         nvarchar(1000) NULL,
    FunFact             nvarchar(500)  NULL,
    -- Resolved / derived values
    CategoryId          int            NULL CONSTRAINT FK_StagingQuestion_Category REFERENCES ref.Category (CategoryId),
    SubCategoryId       int            NULL CONSTRAINT FK_StagingQuestion_SubCategory REFERENCES ref.SubCategory (SubCategoryId),
    DifficultyId        tinyint        NULL CONSTRAINT FK_StagingQuestion_Difficulty REFERENCES ref.Difficulty (DifficultyId),
    QuestionTypeId      int            NULL CONSTRAINT FK_StagingQuestion_QuestionType REFERENCES ref.QuestionType (QuestionTypeId),
    NormalisedQuestion  nvarchar(500)  NULL,
    NormalisedAnswer    nvarchar(200)  NULL,
    DedupHash           binary(32)     NULL,
    TokenHash           binary(32)     NULL,
    -- Outcome
    IngestOutcomeId     tinyint        NULL CONSTRAINT FK_StagingQuestion_Outcome REFERENCES ref.IngestOutcome (IngestOutcomeId),
    QuestionId          int            NULL,       -- the question created from this row
    MatchedQuestionId   int            NULL,       -- the existing question this row duplicates or resembles
    MatchScore          decimal(5,4)   NULL,
    Message             nvarchar(1000) NULL,
    CONSTRAINT UQ_StagingQuestion_Batch_Row UNIQUE (BatchId, RowNumber)
);
GO

IF OBJECT_ID(N'ingest.StagingOption', N'U') IS NULL
CREATE TABLE ingest.StagingOption
(
    StagingQuestionId  int           NOT NULL CONSTRAINT FK_StagingOption_Question REFERENCES ingest.StagingQuestion (StagingQuestionId),
    OptionNumber       tinyint       NOT NULL,
    OptionText         nvarchar(200) NULL,
    NormalisedText     nvarchar(200) NULL,
    CONSTRAINT PK_StagingOption PRIMARY KEY (StagingQuestionId, OptionNumber)
);
GO
