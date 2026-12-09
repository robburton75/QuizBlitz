/*
    QuizBlitz question database - 01 Schemas

    ref     Reference / lookup data (categories, difficulties, themes, statuses, rules, settings)
    content Question bank (questions, answers, options, fun facts, engagement copy, similarity)
    ingest  Source files, ingestion batches and the staging area for .txt imports
    video   Videos built from the bank, the questions used in them, and where they were published

    Every script in this folder is idempotent: it can be run again on an existing database.
    Requires SQL Server 2017 or later (TRANSLATE, STRING_AGG, CREATE OR ALTER).
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

IF SCHEMA_ID(N'ref') IS NULL EXEC (N'CREATE SCHEMA ref AUTHORIZATION dbo;');
GO
IF SCHEMA_ID(N'content') IS NULL EXEC (N'CREATE SCHEMA content AUTHORIZATION dbo;');
GO
IF SCHEMA_ID(N'ingest') IS NULL EXEC (N'CREATE SCHEMA ingest AUTHORIZATION dbo;');
GO
IF SCHEMA_ID(N'video') IS NULL EXEC (N'CREATE SCHEMA video AUTHORIZATION dbo;');
GO
