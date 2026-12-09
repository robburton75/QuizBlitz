# QuizBlitz question database (SQL Server)

A normalised SQL Server database for the question bank. It:

- imports question files with validation and duplicate checks (exact and near-duplicate),
- picks questions for each video while keeping to cooldown rules, so nothing is reused too soon,
- exports each video as the quiz JSON the renderer reads, plus a manifest for `npm run batch`,
- keeps the full history: which file every question came from, which videos used it, and where they were posted.

Requires SQL Server 2017 or later (Express and Developer editions are fine). Tested on SQL Server 2022.

## Setup

1. **Build the database.** Either:
   - open `database/QuizBlitz_full.sql` in SSMS and run it (F5), or
   - `npm run db:build` (uses the connection settings below; creates the database if needed).

   Both are safe to run again: every script is idempotent, and re-running upgrades an existing database
   without touching its data.

2. **Connection settings.** Create `database/db.env` (git-ignored):

   ```ini
   QUIZDB_SERVER=localhost\SQLEXPRESS     # or localhost, or localhost,1433
   QUIZDB_DATABASE=QuizBlitz
   # SQL login:
   QUIZDB_USER=quizblitz
   QUIZDB_PASSWORD=...
   # or Windows authentication instead (leave QUIZDB_USER empty):
   # QUIZDB_TRUSTED=true                  # then run: npm install msnodesqlv8
   # QUIZDB_ODBC_DRIVER=ODBC Driver 18 for SQL Server
   ```

   The same names work as environment variables. For a SQL login on a local Express instance, enable
   "SQL Server and Windows Authentication mode" and TCP/IP in SQL Server Configuration Manager.

3. **Check it works:** `npm run db:test` builds a scratch database `QuizBlitz_Test`, runs 20 end-to-end
   checks (import, duplicates, review, planning, cooldowns, export, render sync) and drops it again.

## Day-to-day workflow

```bash
npm run db:ingest -- questions/ --dry-run                # check new files, change nothing
npm run db:ingest -- questions/                          # import every .txt/.json file in the folder
#   ...review anything held back (see below)...
npm run db:export -- --start 2026-12-14 --days 7 --per-day 3      # plan a week, write quiz JSON + manifest
npm run batch -- --manifest batch/db-2026-12-14/manifest.json      # render
npm run db:sync -- out/batch/db-2026-12-14/batch-report.json       # record what rendered / failed
```

After posting a video:

```sql
EXEC video.usp_RecordPublication @OutputName = 'geography-20261214-12', @PlatformCode = 'TIKTOK',
     @PostUrl = N'https://www.tiktok.com/@you/video/...';
```

### Importing

`npm run db:ingest -- <files or folders>` options: `--dry-run`, `--force` (re-import an unchanged file),
`--category` / `--difficulty` (defaults for rows that don't say), `--report file.json`, `--quiet`.

Each file is imported in one transaction by `ingest.usp_IngestFile`, and every row gets an outcome:

| Outcome | Meaning |
| --- | --- |
| `Inserted` | New question, available for videos |
| `InsertedForReview` | Added but held back: it looks like an existing question (see review below) |
| `ExactDuplicate` | Same question **and** answer already in the bank (after normalising case, punctuation, accents, spacing and a leading "The" on answers). Skipped |
| `DuplicateInFile` | Same question and answer earlier in the same file. Skipped |
| `Invalid` | Skipped, with the reason: missing text, 2-4 options needed, answer not among the options, two identical options, unknown category or difficulty, text too long |

An unchanged file (same SHA-256) is skipped as `AlreadyImported`. The command exits with code 1 if a file
fails or has invalid rows. Every row of every import is kept in `ingest.StagingQuestion` as an audit log.

### Near-duplicate review

New questions are compared with every existing question (all categories) on their significant words
(stop words removed, simple plurals folded). A question is held for review when:

- the wording matches an existing question but the correct answer differs (`SameQuestionDifferentAnswer`),
- the word overlap is at least 0.70 (`SimilarWording`), or
- the correct answer is the same and the overlap is at least 0.40 (`SimilarWordingSameAnswer`).

Thresholds live in `ref.Setting`. To review:

```sql
SELECT * FROM content.vReviewQueue;

EXEC content.usp_ResolveSimilarity @QuestionId = 812, @SimilarQuestionId = 45, @Decision = 'Duplicate';  -- reject the new one
EXEC content.usp_ResolveSimilarity 813, 46, 'Distinct';   -- unrelated, both fine
EXEC content.usp_ResolveSimilarity 814, 47, 'Related';    -- both fine, but never close together (shared cooldown)
```

Rejected questions stay in the table, so the same text is recognised and skipped if it is imported again.

### Cooldowns

`ref.CooldownRule` holds the rules. A rule with no category is the default; add a row with a `CategoryId`
to override it for one category.

| Scope | Default | Rule |
| --- | --- | --- |
| `QUESTION` | 90 days | A question (or one marked Related to it) is not used within 90 days either side of another video using it. Optional `MaxUses` lifetime cap |
| `CORRECT_ANSWER` | 14 days | Two different questions with the same correct answer (e.g. "Canberra") are not used within 14 days |
| `ENGAGEMENT_COPY` | 3 days | Hooks, sub-hooks, closing lines and CTAs not used in the last 3 days are preferred |

Cooldowns are measured from each video's scheduled date (or its first publication date once posted), in
both directions, because videos are usually planned ahead. Within a video, no correct answer repeats and no
two Related questions appear. Among eligible questions the planner prefers the requested difficulty, then
the least used, then the longest unused, then random.

Cancelling a video gives its questions back: `EXEC video.usp_SetVideoStatus 'geography-20261214-12', 'Cancelled';`

### Useful queries

```sql
SELECT * FROM content.vQuestionStock ORDER BY Category, Difficulty;   -- how many questions are free today
SELECT * FROM content.vQuestionDetail WHERE QuestionText LIKE N'%Everest%';
SELECT * FROM video.vVideoSummary ORDER BY ScheduledFor DESC;
SELECT * FROM ingest.vBatchSummary ORDER BY BatchId DESC;
EXEC video.usp_GetVideoJson @OutputName = 'geography-20261214-12';
EXEC video.usp_PlanSchedule @StartDate = '2026-12-14', @Days = 7, @VideosPerDay = 3;   -- plan from SSMS
```

## Schema

Four schemas: `ref` (lookups and rules), `content` (the bank), `ingest` (imports), `video` (usage).

```mermaid
erDiagram
    Category ||--o{ Question : ""
    Difficulty ||--o{ Question : ""
    QuestionStatus ||--o{ Question : ""
    Question ||--|{ QuestionOption : "2-4 options, 1 correct"
    Answer ||--o{ QuestionOption : "shared answer text"
    Question ||--o{ FunFact : ""
    Question ||--o{ QuestionToken : "words for near-dup check"
    Question ||--o{ QuestionSimilarity : "possible duplicates + decision"
    Batch ||--o{ Question : "imported by"
    SourceFile ||--o{ Batch : ""
    Batch ||--o{ StagingQuestion : "every row + outcome"
    StagingQuestion ||--o{ StagingOption : ""
    Video ||--|{ VideoQuestion : "ordered"
    Question ||--o{ VideoQuestion : "usage history"
    VideoQuestion ||--|{ VideoQuestionOption : "option order shown"
    Video ||--|{ VideoCopy : "hook, CTA..."
    EngagementCopy ||--o{ VideoCopy : ""
    Video ||--o{ Publication : "TikTok, Shorts..."
    Category ||--o{ Video : ""
    Theme ||--o{ Video : ""
    CooldownRule }o--|| CooldownScope : ""
```

| Table | Purpose |
| --- | --- |
| `ref.Category`, `ref.CategoryAlias` | Categories (with default theme) and other spellings found in files ("Sports", "GK") |
| `ref.Difficulty`, `ref.Theme`, `ref.Platform` | Lookups. `Theme.Code` = file name in `/themes` |
| `ref.QuestionStatus` | Active, PendingReview, Rejected, Retired |
| `ref.VideoStatus` | Planned, Rendered, Published, Failed, Cancelled (only Cancelled frees content) |
| `ref.CooldownRule`, `ref.CooldownScope` | Cooldown rules |
| `ref.Setting`, `ref.StopWord` | Near-duplicate thresholds and ignored words |
| `content.Question` | Question text, explanation, category, difficulty, status, normalised text + hashes, source file/row |
| `content.Answer` | Each distinct answer text once, shared by all questions offering it |
| `content.QuestionOption` | A question's options and which one is correct (enforced: at most one correct) |
| `content.FunFact` | 0..n fun facts per question; the least used is picked for each video |
| `content.QuestionToken`, `content.QuestionSimilarity` | Near-duplicate detection and review decisions |
| `content.EngagementCopy` | Hooks, sub-hooks, closing lines, CTAs; optional per category; `{category}`, `{categoryLower}`, `{count}` placeholders |
| `ingest.SourceFile`, `ingest.Batch` | Files (by SHA-256) and each import run with its counts |
| `ingest.StagingQuestion`, `ingest.StagingOption` | Every imported row, its outcome and the question it created or matched |
| `video.Video`, `VideoQuestion`, `VideoQuestionOption`, `VideoCopy` | What went into each video, in order, so it can be re-exported identically |
| `video.Publication` | Where and when each video was posted |

## Files

```
database/
├── schema/                     run in order by npm run db:build; each file is idempotent
│   ├── 01_schemas.sql
│   ├── 02_reference_tables.sql
│   ├── 03_ingest_tables.sql
│   ├── 04_content_tables.sql
│   ├── 05_video_tables.sql
│   ├── 06_functions.sql        text normalisation, tokens, cooldown lookup
│   ├── 07_views.sql            usage, availability, review queue, stock, summaries
│   ├── 08_ingest_procedures.sql
│   ├── 09_video_procedures.sql planning, JSON export, status, publication
│   └── 10_seed_reference_data.sql
├── QuizBlitz_full.sql          all of the above in one file for SSMS (npm run db:build -- --bundle)
└── db.env                      your connection settings (git-ignored)
scripts/db/
├── build.ts  ingest.ts  export.ts  sync.ts  test.ts
└── lib/db.ts  lib/parsers.ts   connection, and the file parsers (.json now, .txt once the format is known)
```

To change the schema later, edit the numbered scripts (keeping them idempotent: `IF ... IS NULL CREATE`,
`ALTER TABLE ... ADD` guarded by a column check, `CREATE OR ALTER` for code), then run
`npm run db:build -- --bundle` and `npm run db:test`.

Performance check: 20,000 questions imported in five files of 4,000 took about 10 seconds per file including
near-duplicate checks; planning and exporting 30 five-question videos against that bank took about 40 seconds.
