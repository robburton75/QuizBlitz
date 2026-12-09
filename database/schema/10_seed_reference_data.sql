/*
    QuizBlitz question database - 10 Seed data

    Lookup values are kept in step with this script (MERGE). Tunable data (cooldown rules, settings,
    stop words, engagement copy, aliases) is only inserted when missing, so your own changes are never overwritten.
*/
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO


/* ---- Fixed lookups ------------------------------------------------------------------------------ */
MERGE ref.Difficulty AS t
USING (VALUES (1, 'Easy', N'Easy', 1), (2, 'Medium', N'Medium', 2), (3, 'Hard', N'Hard', 3), (4, 'Expert', N'Expert', 4)) AS s (Id, Code, Name, SortOrder)
   ON t.DifficultyId = s.Id
WHEN MATCHED THEN UPDATE SET Code = s.Code, Name = s.Name, SortOrder = s.SortOrder
WHEN NOT MATCHED THEN INSERT (DifficultyId, Code, Name, SortOrder) VALUES (s.Id, s.Code, s.Name, s.SortOrder);
GO

INSERT ref.DifficultyAlias (Alias, DifficultyId)
SELECT s.Alias, s.Id
FROM (VALUES (N'Very Easy', 1), (N'Beginner', 1), (N'Normal', 2), (N'Difficult', 3), (N'Tough', 3),
             (N'Very Hard', 4), (N'Elite', 4), (N'Fiendish', 4)) AS s (Alias, Id)
WHERE NOT EXISTS (SELECT 1 FROM ref.DifficultyAlias AS a WHERE a.Alias = s.Alias);
GO

MERGE ref.QuestionStatus AS t
USING (VALUES
    (1, 'Active',        N'In the bank and available for videos', 1),
    (2, 'PendingReview', N'Looks like an existing question; waiting for a review decision', 0),
    (3, 'Rejected',      N'Rejected as a duplicate; kept so the same text is recognised if imported again', 0),
    (4, 'Retired',       N'Taken out of use by hand; history kept', 0)
) AS s (Id, Code, Description, IsSelectable)
   ON t.QuestionStatusId = s.Id
WHEN MATCHED THEN UPDATE SET Code = s.Code, Description = s.Description, IsSelectable = s.IsSelectable
WHEN NOT MATCHED THEN INSERT (QuestionStatusId, Code, Description, IsSelectable) VALUES (s.Id, s.Code, s.Description, s.IsSelectable);
GO

MERGE ref.FactCheckStatus AS t
USING (VALUES
    (1, 'Verified',    N'A reference source (or a person) confirms the correct answer', 0, 0),
    (2, 'Disputed',    N'A reference source gives a different answer, or says a wrong option is also right. Kept out of videos until reviewed', 1, 1),
    (3, 'Unconfirmed', N'The source has data for this question but does not list the answer; it may be incomplete. Review when convenient', 0, 1),
    (4, 'NotFound',    N'The question was recognised but the source has no data for it', 0, 0),
    (5, 'Unsupported', N'No automatic check covers this kind of question', 0, 0),
    (6, 'ManualCheck', N'No open source covers this (charts, UK racing ...): check by hand', 0, 0),
    (7, 'SourceError', N'The source could not be reached; checked again on the next run', 0, 0)
) AS s (Id, Code, Description, BlocksUse, InReviewQueue)
   ON t.FactCheckStatusId = s.Id
WHEN MATCHED THEN UPDATE SET Code = s.Code, Description = s.Description, BlocksUse = s.BlocksUse, InReviewQueue = s.InReviewQueue
WHEN NOT MATCHED THEN INSERT (FactCheckStatusId, Code, Description, BlocksUse, InReviewQueue)
     VALUES (s.Id, s.Code, s.Description, s.BlocksUse, s.InReviewQueue);
GO

MERGE ref.CopyType AS t
USING (VALUES
    (1, 'HOOK',                N'Hook',                1),
    (2, 'SUB_HOOK',            N'Sub-hook',            0),
    (3, 'CLOSING_MESSAGE',     N'Closing message',     1),
    (4, 'CLOSING_SUB_MESSAGE', N'Closing sub-message', 0),
    (5, 'CALL_TO_ACTION',      N'Call to action',      0)
) AS s (Id, Code, Name, IsRequired)
   ON t.CopyTypeId = s.Id
WHEN MATCHED THEN UPDATE SET Code = s.Code, Name = s.Name, IsRequired = s.IsRequired
WHEN NOT MATCHED THEN INSERT (CopyTypeId, Code, Name, IsRequired) VALUES (s.Id, s.Code, s.Name, s.IsRequired);
GO

MERGE ref.VideoStatus AS t
USING (VALUES
    (1, 'Planned',   N'Questions chosen and JSON exported; not rendered yet', 1),
    (2, 'Rendered',  N'Video file rendered', 1),
    (3, 'Published', N'Posted to at least one platform', 1),
    (4, 'Failed',    N'Render failed; questions stay reserved until it is re-rendered or cancelled', 1),
    (5, 'Cancelled', N'Dropped; its questions and copy are free to use again', 0)
) AS s (Id, Code, Description, HoldsContent)
   ON t.VideoStatusId = s.Id
WHEN MATCHED THEN UPDATE SET Code = s.Code, Description = s.Description, HoldsContent = s.HoldsContent
WHEN NOT MATCHED THEN INSERT (VideoStatusId, Code, Description, HoldsContent) VALUES (s.Id, s.Code, s.Description, s.HoldsContent);
GO

MERGE ref.Platform AS t
USING (VALUES (1, 'TIKTOK', N'TikTok'), (2, 'YOUTUBE_SHORTS', N'YouTube Shorts'), (3, 'INSTAGRAM_REELS', N'Instagram Reels'),
              (4, 'FACEBOOK_REELS', N'Facebook Reels')) AS s (Id, Code, Name)
   ON t.PlatformId = s.Id
WHEN MATCHED THEN UPDATE SET Code = s.Code, Name = s.Name
WHEN NOT MATCHED THEN INSERT (PlatformId, Code, Name) VALUES (s.Id, s.Code, s.Name);
GO

MERGE ref.IngestOutcome AS t
USING (VALUES
    (1, 'Inserted',          N'New question added to the bank'),
    (2, 'InsertedForReview', N'Added, but held back until a person decides whether it duplicates an existing question'),
    (3, 'ExactDuplicate',    N'Same question and answer already in the bank; skipped'),
    (4, 'DuplicateInFile',   N'Same question and answer appears earlier in the same file; skipped'),
    (5, 'Invalid',           N'Failed validation; skipped (see Message)'),
    (6, 'NearDuplicate',     N'Same answer and the same significant words (plus or minus a few) as an existing question; rejected automatically')
) AS s (Id, Code, Description)
   ON t.IngestOutcomeId = s.Id
WHEN MATCHED THEN UPDATE SET Code = s.Code, Description = s.Description
WHEN NOT MATCHED THEN INSERT (IngestOutcomeId, Code, Description) VALUES (s.Id, s.Code, s.Description);
GO

MERGE ref.BatchStatus AS t
USING (VALUES (1, 'Running', N'Import in progress'), (2, 'Completed', N'Import finished'),
              (3, 'Failed', N'Import failed and was rolled back (see ErrorMessage)')) AS s (Id, Code, Description)
   ON t.BatchStatusId = s.Id
WHEN MATCHED THEN UPDATE SET Code = s.Code, Description = s.Description
WHEN NOT MATCHED THEN INSERT (BatchStatusId, Code, Description) VALUES (s.Id, s.Code, s.Description);
GO

MERGE ref.SimilarityStatus AS t
USING (VALUES
    (1, 'Pending',   N'Waiting for a decision'),
    (2, 'Duplicate', N'The newer question duplicates the older one and was rejected'),
    (3, 'Distinct',  N'Different questions; no link'),
    (4, 'Related',   N'Different questions that share a cooldown'),
    (5, 'Closed',    N'No longer relevant because one of the questions was rejected')
) AS s (Id, Code, Description)
   ON t.SimilarityStatusId = s.Id
WHEN MATCHED THEN UPDATE SET Code = s.Code, Description = s.Description
WHEN NOT MATCHED THEN INSERT (SimilarityStatusId, Code, Description) VALUES (s.Id, s.Code, s.Description);
GO

MERGE ref.CooldownScope AS t
USING (VALUES
    (1, 'QUESTION',        N'The same question (and questions marked Related to it)'),
    (2, 'CORRECT_ANSWER',  N'Any question with the same correct answer, e.g. two different questions answered "Canberra"'),
    (3, 'ENGAGEMENT_COPY', N'Hooks, closing lines and calls to action (soft: reused when nothing else is available)')
) AS s (Id, Code, Description)
   ON t.CooldownScopeId = s.Id
WHEN MATCHED THEN UPDATE SET Code = s.Code, Description = s.Description
WHEN NOT MATCHED THEN INSERT (CooldownScopeId, Code, Description) VALUES (s.Id, s.Code, s.Description);
GO

/* ---- Themes and categories (match the files in /themes) ------------------------------------------ */
MERGE ref.Theme AS t
USING (VALUES ('geography', N'Geography'), ('history', N'History'), ('science', N'Science'), ('sport', N'Sport'),
              ('generalknowledge', N'General Knowledge')) AS s (Code, Name)
   ON t.Code = s.Code
WHEN NOT MATCHED THEN INSERT (Code, Name) VALUES (s.Code, s.Name);
GO

MERGE ref.Category AS t
USING (VALUES ('GEOGRAPHY', N'Geography', 'geography'), ('HISTORY', N'History', 'history'), ('SCIENCE', N'Science', 'science'),
              ('SPORT', N'Sport', 'sport'), ('GENERAL_KNOWLEDGE', N'General Knowledge', 'generalknowledge'),
              ('MYTHOLOGY', N'Mythology', 'history'),
              ('MUSIC', N'Music', 'generalknowledge'), ('FILM', N'Film', 'generalknowledge'),
              ('TELEVISION', N'Television', 'generalknowledge'), ('CELEBRITY', N'Celebrity', 'generalknowledge'),
              ('ENTERTAINMENT', N'Entertainment', 'generalknowledge'), ('LITERATURE', N'Literature', 'history'),
              ('LANGUAGE', N'Language', 'generalknowledge'), ('WORDPLAY', N'Wordplay', 'generalknowledge'),
              ('ART', N'Art', 'history'), ('NATURAL_WORLD', N'Natural World', 'science'),
              ('MATH', N'Math', 'science'), ('TECHNOLOGY', N'Technology', 'science'),
              ('FOOD_DRINK', N'Food & Drink', 'generalknowledge'),
              ('HOBBIES_PASTIMES', N'Hobbies & Pastimes', 'generalknowledge')) AS s (Code, Name, ThemeCode)
   ON t.Code = s.Code
WHEN NOT MATCHED THEN INSERT (Code, Name, DefaultThemeId) VALUES (s.Code, s.Name, (SELECT ThemeId FROM ref.Theme WHERE Code = s.ThemeCode));
GO

INSERT ref.CategoryAlias (Alias, CategoryId)
SELECT s.Alias, c.CategoryId
FROM (VALUES (N'Sports', 'SPORT'), (N'GK', 'GENERAL_KNOWLEDGE'), (N'General', 'GENERAL_KNOWLEDGE'),
             (N'GeneralKnowledge', 'GENERAL_KNOWLEDGE'), (N'Geo', 'GEOGRAPHY'),
             (N'Nature', 'NATURAL_WORLD'), (N'TV', 'TELEVISION'), (N'Films', 'FILM'), (N'Movies', 'FILM'),
             (N'Maths', 'MATH'), (N'Mathematics', 'MATH'), (N'Food and Drink', 'FOOD_DRINK'),
             (N'Hobbies and Pastimes', 'HOBBIES_PASTIMES'), (N'Celebrities', 'CELEBRITY')) AS s (Alias, CategoryCode)
JOIN ref.Category AS c ON c.Code = s.CategoryCode
WHERE NOT EXISTS (SELECT 1 FROM ref.CategoryAlias AS a WHERE a.Alias = s.Alias);
GO

/* ---- Cooldown rules (defaults; add category-specific rows to override) ---------------------------- */
INSERT ref.CooldownRule (CooldownScopeId, CategoryId, CooldownDays, MaxUses, Notes)
SELECT sc.CooldownScopeId, NULL, s.Days, NULL, s.Notes
FROM (VALUES ('QUESTION', 90, N'A question is not repeated within 90 days'),
             ('CORRECT_ANSWER', 14, N'The same correct answer is not repeated within 14 days'),
             ('ENGAGEMENT_COPY', 3, N'Prefer hooks/CTAs not used in the last 3 days')) AS s (Scope, Days, Notes)
JOIN ref.CooldownScope AS sc ON sc.Code = s.Scope
WHERE NOT EXISTS (SELECT 1 FROM ref.CooldownRule AS r WHERE r.CooldownScopeId = sc.CooldownScopeId AND r.CategoryId IS NULL);
GO

/* ---- Settings ------------------------------------------------------------------------------------ */
INSERT ref.Setting (SettingKey, SettingValue, Description)
SELECT s.k, s.v, s.d
FROM (VALUES
    ('NearDuplicateThreshold', N'0.70', N'Word-overlap score (0-1) from which a new question is held for review'),
    ('SameAnswerThreshold',    N'0.60', N'Lower word-overlap score that is enough when the correct answer is also the same'),
    ('MinSharedTokens',        N'2',    N'Minimum number of shared significant words before two questions are compared'),
    ('AutoResolveSimilar',     N'1',    N'1 = settle clear-cut near-duplicates automatically (see ingest.usp_IngestFile); 0 = send every match to review'),
    ('OptionsPerQuestion',     N'3',    N'Options shown per question; questions with fewer get wrong answers picked from similar questions'),
    ('DefaultThemeCode',       N'generalknowledge', N'Theme for categories created automatically by imports (--create-categories)'),
    ('FactCheckBlockDisputed', N'1',    N'1 = questions whose fact check is Disputed are not picked for new videos until reviewed'),
    ('FactCheckManualDays',    N'3650', N'Days a manual "this question is correct" decision overrules automatic disagreements'),
    ('FactCheckManualDaysTimeSensitive', N'90', N'The same for time-sensitive questions, which need confirming again sooner')
) AS s (k, v, d)
WHERE NOT EXISTS (SELECT 1 FROM ref.Setting AS x WHERE x.SettingKey = s.k);
GO

/* ---- Stop words (ignored by the near-duplicate check) --------------------------------------------- */
INSERT ref.StopWord (Word)
SELECT s.w
FROM (VALUES (N'a'),(N'an'),(N'the'),(N'of'),(N'in'),(N'on'),(N'at'),(N'to'),(N'for'),(N'by'),(N'with'),(N'from'),(N'and'),
             (N'or'),(N'is'),(N'are'),(N'was'),(N'were'),(N'be'),(N'been'),(N'being'),(N'which'),(N'what'),(N'who'),(N'whom'),
             (N'whose'),(N'when'),(N'where'),(N'why'),(N'how'),(N'do'),(N'does'),(N'did'),(N'this'),(N'that'),(N'these'),
             (N'those'),(N'it'),(N'its'),(N'as'),(N'into'),(N'than'),(N'then'),(N'has'),(N'have'),(N'had'),(N'there'),
             (N'their'),(N'they'),(N'he'),(N'she'),(N'his'),(N'her'),(N'you'),(N'your'),(N'can'),(N'could'),(N'would'),
             (N'will'),(N'shall'),(N'should'),(N'many'),(N'much'),(N'following'),(N'these'),(N'called'),(N'known'),
             (N'name'),(N'named'),(N'about'),(N'also'),(N'only'),(N'one'),(N'not'),(N's'),(N'all'),(N'any'),(N'some'),
             (N'most'),(N'more'),(N'out'),(N'up'),(N'if'),(N'so'),(N'such'),(N'whom'),(N'every'),(N'each'),(N'per'),
             (N'figure'),(N'mythology'),(N'person'),(N'thing')) AS s (w)
WHERE NOT EXISTS (SELECT 1 FROM ref.StopWord AS x WHERE x.Word = s.w)
GROUP BY s.w;
GO

/* ---- Engagement copy (from batch/engagement-copy.json) -------------------------------------------- */
INSERT content.EngagementCopy (CopyTypeId, CategoryId, CopyText)
SELECT ct.CopyTypeId, NULL, s.CopyText
FROM (VALUES
    ('HOOK', N'Can You Get All {count} Correct?'),
    ('HOOK', N'95% Fail This {category} Quiz'),
    ('HOOK', N'Think You Know Your {category}?'),
    ('HOOK', N'Only Experts Pass This {category} Challenge'),
    ('HOOK', N'Test Your {category} Knowledge'),
    ('HOOK', N'{count} Questions. Zero Mistakes?'),
    ('SUB_HOOK', N'Answer before the timer runs out'),
    ('SUB_HOOK', N'Most people get at least one wrong'),
    ('SUB_HOOK', N'Comment your answers as you go'),
    ('SUB_HOOK', N'Think fast!'),
    ('CLOSING_MESSAGE', N'How Did You Do?'),
    ('CLOSING_MESSAGE', N'Which Question Did You Find Hardest?'),
    ('CLOSING_MESSAGE', N'Did Any Of Those Catch You Out?'),
    ('CLOSING_SUB_MESSAGE', N'Let Us Know In The Comments'),
    ('CLOSING_SUB_MESSAGE', N'Challenge A Friend'),
    ('CLOSING_SUB_MESSAGE', N'Think You Can Beat Tomorrow''s Quiz?'),
    ('CALL_TO_ACTION', N'Follow For More Daily Quizzes'),
    ('CALL_TO_ACTION', N'New Challenge Tomorrow'),
    ('CALL_TO_ACTION', N'Follow For More {category} Quizzes'),
    ('CALL_TO_ACTION', N'More Questions Coming Soon')
) AS s (TypeCode, CopyText)
JOIN ref.CopyType AS ct ON ct.Code = s.TypeCode
WHERE NOT EXISTS (SELECT 1 FROM content.EngagementCopy AS x WHERE x.CopyTypeId = ct.CopyTypeId AND x.CategoryId IS NULL AND x.CopyText = s.CopyText);
GO
