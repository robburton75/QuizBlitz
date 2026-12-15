-- Opt-in migration, run only against an existing QuizBlitz database.
SET XACT_ABORT ON;
BEGIN TRANSACTION;
IF OBJECT_ID('ingest.usp_IngestFile','P') IS NULL THROW 51000,'Build the QuizBlitz database first',1;
IF SCHEMA_ID('youtube') IS NULL EXEC('CREATE SCHEMA youtube');
IF OBJECT_ID('youtube.Control') IS NULL BEGIN
 CREATE TABLE youtube.Control(
 Id int PRIMARY KEY CHECK(Id=1), PauseReason nvarchar(200), UntilUtc datetime2,
 Lease uniqueidentifier, LeaseEnd datetime2, Failures int DEFAULT 0 NOT NULL,
 GapSeconds int NOT NULL DEFAULT 30 CHECK(GapSeconds>=30),
 HourCap int NOT NULL DEFAULT 40 CHECK(HourCap BETWEEN 1 AND 40),
 DayCap int NOT NULL DEFAULT 150 CHECK(DayCap BETWEEN 1 AND 150),
 BatchSize int NOT NULL DEFAULT 20 CHECK(BatchSize BETWEEN 1 AND 20),
 RestMinutes int NOT NULL DEFAULT 15 CHECK(RestMinutes>=15),
 BatchCount int NOT NULL DEFAULT 0, RestUntil datetime2);
 INSERT youtube.Control(Id) VALUES(1);
END;
IF OBJECT_ID('youtube.Source') IS NULL
 CREATE TABLE youtube.Source(Id int IDENTITY PRIMARY KEY, Kind varchar(12) NOT NULL,
 Url nvarchar(400) COLLATE Latin1_General_100_BIN2 UNIQUE NOT NULL, LastScan datetime2);
IF OBJECT_ID('youtube.Video') IS NULL
 CREATE TABLE youtube.Video(
 VideoId varchar(11) COLLATE Latin1_General_100_BIN2 PRIMARY KEY, Title nvarchar(512), Seconds int,
 Discovered datetime2 NOT NULL DEFAULT SYSUTCDATETIME(),
 Download varchar(20) NOT NULL DEFAULT 'Pending', Attempts int NOT NULL DEFAULT 0, RetryAt datetime2,
 Transcript nvarchar(max), Analysis varchar(20) NOT NULL DEFAULT 'Waiting',
 ExportId uniqueidentifier, ImportId int REFERENCES ingest.Batch(BatchId), Evidence nvarchar(max));
IF OBJECT_ID('youtube.VideoSource') IS NULL
 CREATE TABLE youtube.VideoSource(SourceId int REFERENCES youtube.Source(Id),
 VideoId varchar(11) COLLATE Latin1_General_100_BIN2 REFERENCES youtube.Video(VideoId),
 PRIMARY KEY(SourceId,VideoId));
IF OBJECT_ID('youtube.RequestLog') IS NULL BEGIN
 CREATE TABLE youtube.RequestLog(Token uniqueidentifier PRIMARY KEY, Started datetime2 NOT NULL DEFAULT SYSUTCDATETIME(),
 Kind varchar(12) NOT NULL, Target nvarchar(400) NOT NULL, Outcome varchar(30), Detail nvarchar(500));
 CREATE INDEX IX_request ON youtube.RequestLog(Kind,Started);
END;
COMMIT;
GO
CREATE OR ALTER VIEW youtube.QuestionSource AS
SELECT v.VideoId,v.ExportId,v.ImportId,s.RowNumber,s.QuestionId,s.MatchedQuestionId,
 JSON_VALUE(v.Evidence,CONCAT('$[',s.RowNumber-1,'].source')) AS EvidenceUrl
FROM youtube.Video v JOIN ingest.StagingQuestion s ON s.BatchId=v.ImportId;
