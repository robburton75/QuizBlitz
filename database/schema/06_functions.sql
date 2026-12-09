/*
    QuizBlitz question database - 06 Functions

    The text normalisation used for duplicate detection lives here and only here, so the database is the
    single source of truth (the import scripts never normalise text themselves).
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO


/*
    Normalises text for comparison:
      "What's the capital of Côte d'Ivoire?"  ->  "what s the capital of cote d ivoire"
    lower case, accents removed, & -> and, punctuation -> space, whitespace collapsed, trimmed.
*/
CREATE OR ALTER FUNCTION content.fn_NormaliseText (@Text nvarchar(1000))
RETURNS nvarchar(1000)
WITH SCHEMABINDING, RETURNS NULL ON NULL INPUT
AS
BEGIN
    DECLARE @s nvarchar(1000) = LOWER(@Text);

    -- Typographic quotes, dashes and ellipsis to plain characters
    SET @s = REPLACE(REPLACE(REPLACE(REPLACE(@s, NCHAR(8216), N''''), NCHAR(8217), N''''), NCHAR(8220), N'"'), NCHAR(8221), N'"');
    SET @s = REPLACE(REPLACE(REPLACE(@s, NCHAR(8211), N'-'), NCHAR(8212), N'-'), NCHAR(8230), N' ');
    SET @s = REPLACE(@s, N'&', N' and ');

    -- Remove accents (é -> e, ü -> u). Characters with no plain equivalent become '?', which is removed below.
    SET @s = CAST(CAST(@s COLLATE SQL_Latin1_General_CP1253_CI_AI AS varchar(1000)) AS nvarchar(1000));

    -- Punctuation and control characters to spaces
    DECLARE @punct nvarchar(50) = N'.,;:!?''"()[]{}-/\|*_+=<>#~`^@%$' + NCHAR(9) + NCHAR(10) + NCHAR(13);
    SET @s = TRANSLATE(@s, @punct, REPLICATE(N' ', LEN(@punct)));

    -- Collapse runs of spaces (NCHAR(1) never survives the steps above)
    SET @s = REPLACE(REPLACE(REPLACE(@s, N' ', N' ' + NCHAR(1)), NCHAR(1) + N' ', N''), NCHAR(1), N'');

    RETURN LTRIM(RTRIM(@s));
END;
GO

/* Answers are also compared without a leading article: "The Nile" = "Nile". */
CREATE OR ALTER FUNCTION content.fn_NormaliseAnswer (@Text nvarchar(1000))
RETURNS nvarchar(1000)
WITH RETURNS NULL ON NULL INPUT
AS
BEGIN
    DECLARE @s nvarchar(1000) = content.fn_NormaliseText(@Text);
    IF @s LIKE N'the _%' SET @s = SUBSTRING(@s, 5, 1000);
    ELSE IF @s LIKE N'an _%' SET @s = SUBSTRING(@s, 4, 1000);
    ELSE IF @s LIKE N'a _%' SET @s = SUBSTRING(@s, 3, 1000);
    RETURN @s;
END;
GO

/*
    Significant words of an already-normalised text, for near-duplicate detection:
    stop words removed, single letters removed (single digits kept), naive plural stemming ("hearts" -> "heart").
*/
CREATE OR ALTER FUNCTION content.fn_Tokens (@NormalisedText nvarchar(1000))
RETURNS TABLE
AS
RETURN
    SELECT DISTINCT
        Token = CAST(CASE
                        WHEN LEN(w.value) > 3 AND RIGHT(w.value, 1) = N's' AND RIGHT(w.value, 2) NOT IN (N'ss', N'us', N'is')
                            THEN LEFT(w.value, LEN(w.value) - 1)
                        ELSE w.value
                     END AS nvarchar(50))
    FROM STRING_SPLIT(@NormalisedText, N' ') AS w
    WHERE w.value <> N''
      AND (LEN(w.value) > 1 OR w.value LIKE N'[0-9]')
      AND NOT EXISTS (SELECT 1 FROM ref.StopWord AS sw WHERE sw.Word = w.value);
GO

/* Numeric setting, with a fallback when the key is missing. */
CREATE OR ALTER FUNCTION ref.fn_SettingDecimal (@Key varchar(50), @Default decimal(18,4))
RETURNS decimal(18,4)
AS
BEGIN
    RETURN COALESCE((SELECT TRY_CAST(SettingValue AS decimal(18,4)) FROM ref.Setting WHERE SettingKey = @Key), @Default);
END;
GO

/*
    Effective cooldown rule for a scope ('QUESTION', 'CORRECT_ANSWER', 'ENGAGEMENT_COPY') and category:
    the category's own rule if there is one, otherwise the default (CategoryId NULL), otherwise no cooldown.
*/
CREATE OR ALTER FUNCTION ref.fn_CooldownRule (@ScopeCode varchar(30), @CategoryId int)
RETURNS TABLE
AS
RETURN
    SELECT TOP (1) r.CooldownDays, r.MaxUses
    FROM ref.CooldownRule AS r
    JOIN ref.CooldownScope AS s ON s.CooldownScopeId = r.CooldownScopeId
    WHERE s.Code = @ScopeCode
      AND (r.CategoryId = @CategoryId OR r.CategoryId IS NULL)
    ORDER BY CASE WHEN r.CategoryId IS NULL THEN 1 ELSE 0 END;
GO

/* The significant words of a normalised text, sorted and space-separated: equal keys = same wording apart from filler words. */
CREATE OR ALTER FUNCTION content.fn_TokenKey (@NormalisedText nvarchar(1000))
RETURNS nvarchar(1000)
AS
BEGIN
    RETURN (SELECT STRING_AGG(CAST(t.Token AS nvarchar(1000)), N' ') WITHIN GROUP (ORDER BY t.Token)
            FROM content.fn_Tokens(@NormalisedText) AS t);
END;
GO
