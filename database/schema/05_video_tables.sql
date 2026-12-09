/*
    QuizBlitz question database - 05 Video tables

    Video                One planned / rendered / published video.
    VideoCopy            The engagement copy (hook, CTA ...) chosen for a video.
    VideoQuestion        The questions in a video, in order, and the fun fact shown with each.
    VideoQuestionOption  The order the options were shown in, so a video can be exported again identically.
    Publication          Where and when a video was posted.

    Usage history and cooldowns are derived from these tables (see 07_views.sql).
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO


IF OBJECT_ID(N'video.Video', N'U') IS NULL
CREATE TABLE video.Video
(
    VideoId          int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Video PRIMARY KEY,
    OutputName       varchar(100)  NOT NULL CONSTRAINT UQ_Video_OutputName UNIQUE,  -- file name used by the renderer
    CategoryId       int           NOT NULL CONSTRAINT FK_Video_Category REFERENCES ref.Category (CategoryId),
    DifficultyId     tinyint       NOT NULL CONSTRAINT FK_Video_Difficulty REFERENCES ref.Difficulty (DifficultyId),
    ThemeId          int           NOT NULL CONSTRAINT FK_Video_Theme REFERENCES ref.Theme (ThemeId),
    VideoStatusId    tinyint       NOT NULL CONSTRAINT FK_Video_Status REFERENCES ref.VideoStatus (VideoStatusId),
    QuestionCount    tinyint       NOT NULL CONSTRAINT CK_Video_QuestionCount CHECK (QuestionCount BETWEEN 1 AND 20),
    ScheduledFor     date          NOT NULL,   -- planned posting date; cooldowns are measured from it
    CreatedAt        datetime2(0)  NOT NULL CONSTRAINT DF_Video_CreatedAt DEFAULT (SYSUTCDATETIME()),
    StatusChangedAt  datetime2(0)  NOT NULL CONSTRAINT DF_Video_StatusChangedAt DEFAULT (SYSUTCDATETIME()),
    RenderedAt       datetime2(0)  NULL,
    OutputPath       nvarchar(1000) NULL,
    DurationSeconds  decimal(7,2)  NULL,
    Notes            nvarchar(1000) NULL
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Video_ScheduledFor')
    CREATE INDEX IX_Video_ScheduledFor ON video.Video (ScheduledFor) INCLUDE (VideoStatusId, CategoryId);
GO

IF OBJECT_ID(N'video.VideoCopy', N'U') IS NULL
CREATE TABLE video.VideoCopy
(
    VideoId           int      NOT NULL CONSTRAINT FK_VideoCopy_Video REFERENCES video.Video (VideoId),
    CopyTypeId        tinyint  NOT NULL CONSTRAINT FK_VideoCopy_Type REFERENCES ref.CopyType (CopyTypeId),
    EngagementCopyId  int      NOT NULL CONSTRAINT FK_VideoCopy_Copy REFERENCES content.EngagementCopy (EngagementCopyId),
    CONSTRAINT PK_VideoCopy PRIMARY KEY (VideoId, CopyTypeId)
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_VideoCopy_Copy')
    CREATE INDEX IX_VideoCopy_Copy ON video.VideoCopy (EngagementCopyId);
GO

IF OBJECT_ID(N'video.VideoQuestion', N'U') IS NULL
CREATE TABLE video.VideoQuestion
(
    VideoId     int      NOT NULL CONSTRAINT FK_VideoQuestion_Video REFERENCES video.Video (VideoId),
    Position    tinyint  NOT NULL,
    QuestionId  int      NOT NULL CONSTRAINT FK_VideoQuestion_Question REFERENCES content.Question (QuestionId),
    FunFactId   int      NULL CONSTRAINT FK_VideoQuestion_FunFact REFERENCES content.FunFact (FunFactId),
    CONSTRAINT PK_VideoQuestion PRIMARY KEY (VideoId, Position),
    CONSTRAINT UQ_VideoQuestion_Question UNIQUE (VideoId, QuestionId)
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_VideoQuestion_Question')
    CREATE INDEX IX_VideoQuestion_Question ON video.VideoQuestion (QuestionId) INCLUDE (VideoId);
GO

IF OBJECT_ID(N'video.VideoQuestionOption', N'U') IS NULL
CREATE TABLE video.VideoQuestionOption
(
    VideoId       int      NOT NULL,
    Position      tinyint  NOT NULL,
    DisplayOrder  tinyint  NOT NULL,
    AnswerId      int      NOT NULL CONSTRAINT FK_VideoQuestionOption_Answer REFERENCES content.Answer (AnswerId),
    CONSTRAINT PK_VideoQuestionOption PRIMARY KEY (VideoId, Position, DisplayOrder),
    CONSTRAINT FK_VideoQuestionOption_VideoQuestion FOREIGN KEY (VideoId, Position) REFERENCES video.VideoQuestion (VideoId, Position)
);
GO

IF OBJECT_ID(N'video.Publication', N'U') IS NULL
CREATE TABLE video.Publication
(
    PublicationId   int IDENTITY(1,1) NOT NULL CONSTRAINT PK_Publication PRIMARY KEY,
    VideoId         int            NOT NULL CONSTRAINT FK_Publication_Video REFERENCES video.Video (VideoId),
    PlatformId      tinyint        NOT NULL CONSTRAINT FK_Publication_Platform REFERENCES ref.Platform (PlatformId),
    PublishedAt     datetime2(0)   NOT NULL,
    PostUrl         nvarchar(1000) NULL,
    ExternalPostId  nvarchar(200)  NULL,
    CONSTRAINT UQ_Publication_Video_Platform UNIQUE (VideoId, PlatformId)
);
GO
