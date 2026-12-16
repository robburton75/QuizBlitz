# QuizBlitz question database (SQL Server)

A normalised SQL Server database for the question bank. It:

- imports question files with validation and duplicate checks (exact and near-duplicate),
- picks questions for each video while keeping to cooldown rules, so nothing is reused too soon,
- exports each video as the quiz JSON the renderer reads, plus a manifest for `npm run batch`,
- keeps the full history: which file every question came from, which videos used it, and where they were posted.
- fact-checks questions against open sources (Wikidata, MusicBrainz, TMDb/OMDb, REST Countries, Jolpica F1), keeps
  unverified questions in the bank for future review, and checks every question again when a quiz set
  is built. See [FACTCHECK.md](FACTCHECK.md).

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

3. **Check it works:** `npm run db:test` builds a scratch database `QuizBlitz_Test`, runs 31 end-to-end
   checks (import, duplicates, review, planning, cooldowns, export, render sync, fact checks) and drops it again.

## Day-to-day workflow

```bash
npm run db:ingest -- questions/ --dry-run                # check new files, change nothing
npm run db:ingest -- questions/                          # import every .txt/.json file in the folder
#   ...review anything held back (see below)...
npm run factcheck                                        # check new questions against reference sources
#   ...review: SELECT * FROM content.vFactCheckQueue (see FACTCHECK.md)...
npm run db:export -- --stock                               # ready, held and inactive counts before cooldowns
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
`--category` / `--difficulty` (defaults for rows that don't say), `--create-categories` (add categories the
database doesn't know yet, instead of rejecting those rows), `--report file.json`, `--quiet`.

#### File formats

Any table with a header row, as `.csv`, `.tsv` or `.txt`: comma, semicolon, tab or pipe separated (detected
automatically), quoted fields allowed, UTF-8 or Windows-1252 (Excel). Columns can be in any order, extra
columns are ignored (and listed), and names are matched loosely:

| Field | Column names accepted (case, spaces and `_` ignored) | Required |
| --- | --- | --- |
| Question | `question`, `question_text`, `q`, `text`, `prompt` | yes |
| Correct answer | `answer`, `correct_answer`, `correct`, `solution`; a letter (`B`) picks from the option columns | yes |
| Options | `options` / `choices` (`A \| B \| C` or JSON), or `option1..4` / `option_a..d`, or `wrong1..3` / `incorrect1..3` / `distractor1..3` | no |
| Category | `category`, `topic`, `subject`: a category name, code or alias (`Sports`, `Nature`, `TV`, `Maths` ...) | yes (or `--category`) |
| Sub-category | `sub_category`, `subtopic`, `section` | no |
| Difficulty | `difficulty`, `level`: `Easy` `Medium` `Hard` `Expert`, `1`-`4`, or an alias such as `Very Hard` (`ref.DifficultyAlias`) | yes (or `--difficulty`) |
| Question type | `question_type`, `type` | no |
| Trap question | `is_trap`, `trap`, `trick`: True/False, Yes/No, 1/0 | no |
| Explanation, fun fact | `explanation`, `fun_fact` / `trivia` | no |
| Source id | `id`, `question_id`, `ref` | no |

Categories already set up: Geography, History, Science, Sport, General Knowledge, Mythology, Music, Film,
Television, Celebrity, Entertainment, Literature, Language, Wordplay, Art, Natural World, Math, Technology,
Food & Drink, Hobbies & Pastimes. Add others in `ref.Category` / `ref.CategoryAlias`, or import with
`--create-categories`.

**Wording repairs:** questions that start "Name the" and end with "?" but don't read as a sentence are
reworded on import: *"Name the is the highest hand in poker?"* becomes *"What is the highest hand in poker?"*
and *"Name the artist released 'Royals'?"* becomes *"Which artist released 'Royals'?"*. Ones that already read
fine (*"Name the author of 'Emma'?"*) are left alone. The import lists how many were reworded per file.

JSON works too: a quiz file, `batch/question-bank.json`, or an array of question objects. A `.txt` that is not
a table (free-form text) is refused with a clear message, so a parser can be added for it.

**Questions without wrong answers** (like the mythology files, which only give the answer) are fine: when a
video is planned, each question is topped up to 3 options (`OptionsPerQuestion` in `ref.Setting`) with correct
answers of other Ready questions, most similar first: same sub-category, then same sub-category group ("Norse
Mythology"), then the same category, preferring questions that start with the same word (who/what/which).
Add your own wrong answers in the file whenever the automatic ones would be too easy or don't fit.

**No explanation** is fine too: the answer screen then shows just the answer.

Each file is imported in one transaction by `ingest.usp_IngestFile`, and every row gets an outcome:

| Outcome | Meaning |
| --- | --- |
| `Inserted` | New question, available for videos |
| `InsertedForReview` | Added but held back: it looks like an existing question (see review below) |
| `ExactDuplicate` | Same question **and** answer already in the bank. Skipped. "Same" ignores case, punctuation, accents, spacing, a leading "The" on answers, and filler words: *"Which Greek figure is the god of the sea? (Greek mythology)"* = *"Who is the god of the sea in Greek mythology?"* = *"Who is the god of the sea?"* in a Greek Mythology sub-category |
| `DuplicateInFile` | The same, earlier in the same file. Skipped |
| `NearDuplicate` | Same answer as an existing question, and one question's significant words are all in the other (*"Multiply 43 by 17."* / *"What is 43 × 17?"*). Rejected automatically (see below) |
| `Invalid` | Skipped, with the reason: missing text, 2-4 options needed, answer not among the options, two identical options, unknown category or difficulty, text too long |

A duplicate still adds what the bank copy is missing: the trap flag, sub-category, question type, explanation
or a new fun fact. If the bank wording doesn't name its topic ("Who is the god of the sea?") and the duplicate
does ("... in Greek mythology?"), the clearer wording replaces it (the shortest such variant; only while the
question hasn't been used in a video; the old wording is kept in `Notes`).

An unchanged file (same SHA-256) is skipped as `AlreadyImported`. The command exits with code 1 if a file
fails or has invalid rows. Every row of every import is kept in `ingest.StagingQuestion` as an audit log.

### Near-duplicate review

New questions are compared with every existing question (all categories) on their significant words
(stop words removed, simple plurals folded). A pair is a match when:

- the wording matches an existing question but the correct answer differs (`SameQuestionDifferentAnswer`),
- the word overlap is at least 0.70 (`SimilarWording`), or
- the correct answer is the same and the overlap is at least 0.60 (`SimilarWordingSameAnswer`).

Most matches are clear-cut, so they are settled automatically (`ReviewedBy = 'auto'` in
`content.QuestionSimilarity`, so you can see and overturn them):

| Match | Decision |
| --- | --- |
| Same answer, and one question's words are all in the other | **Duplicate**: the new question is rejected (`NearDuplicate`) |
| Same answer, each has words the other lacks (*"Main language of Lebanon?"* / *"... of Palestine?"*) | **Related**: both kept, shared cooldown, never in the same video |
| Different answers that share no word (*"Chemical symbol Hg?"* / *"Chemical symbol S?"*) | **Distinct**: both kept |
| Anything else: same wording with a different answer, or answers that overlap (*"Austen"* / *"Jane Austen"*) | held for **review** |

Set `AutoResolveSimilar` to `0` in `ref.Setting` to send every match to review instead.

Questions that merely share an answer ("Who killed Osiris?" / "Who is the god of storms?", both Set) are not
flagged: the `CORRECT_ANSWER` cooldown already keeps them apart.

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
| `ref.SubCategory` | Sub-categories from the files (added automatically); `GroupName` = the part before " - " |
| `ref.Difficulty` | Easy, Medium, Hard, Expert (files may use 1-4) |
| `ref.QuestionType`, `ref.Theme`, `ref.Platform` | Lookups. `Theme.Code` = file name in `/themes` |
| `ref.QuestionStatus` | Active, PendingReview, Rejected, Retired |
| `ref.VideoStatus` | Planned, Rendered, Published, Failed, Cancelled (only Cancelled frees content) |
| `ref.CooldownRule`, `ref.CooldownScope` | Cooldown rules |
| `ref.Setting`, `ref.StopWord` | Near-duplicate thresholds and ignored words |
| `content.Question` | Question text, optional explanation, category, sub-category, difficulty, type, trap flag, status, normalised text + hashes, source file/row/id |
| `content.Answer` | Each distinct answer text once, shared by all questions offering it |
| `content.QuestionOption` | A question's own options (1-4) and which one is correct (enforced: at most one correct) |
| `content.FunFact` | 0..n fun facts per question; the least used is picked for each video |
| `content.QuestionToken`, `content.QuestionSimilarity` | Near-duplicate detection and review decisions |
| `content.EngagementCopy` | Hooks, sub-hooks, closing lines, CTAs; optional per category; `{category}`, `{categoryLower}`, `{count}` placeholders |
| `ingest.SourceFile`, `ingest.Batch` | Files (by SHA-256) and each import run with its counts |
| `ingest.StagingQuestion`, `ingest.StagingOption` | Every imported row, its outcome and the question it created or matched |
| `video.Video`, `VideoQuestion`, `VideoQuestionOption`, `VideoCopy` | What went into each video, in order, so it can be re-exported identically |
| `video.Publication` | Where and when each video was posted |
| `ref.FactCheckStatus` | Verified, Disputed, Unconfirmed, NotFound, Unsupported, ManualCheck, SourceError |
| `content.vQuestionReadiness` | Ready, Held or Inactive for each stored question, with its verification reason |
| `content.FactCheck` | Every fact check of a question: source, link, what the source says, bank or build (with the video), manual decisions |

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
│   ├── 10_seed_reference_data.sql   lookups, Mythology category, cooldowns, settings, stop words, copy
│   └── 11_factcheck.sql        recording fact checks, review decisions, review queue
├── FACTCHECK.md                fact checking: sources, statuses, review, build-time rules
├── QuizBlitz_full.sql          all of the above in one file for SSMS (npm run db:build -- --bundle)
└── db.env                      your connection settings (git-ignored)
scripts/db/
├── build.ts  ingest.ts  export.ts  sync.ts  test.ts
└── lib/db.ts  lib/parsers.ts   connection, and the file parsers (CSV/TSV/text tables and JSON)
scripts/factcheck/              npm run factcheck: rules (claims.ts), sources/, engine, build-time step (build.ts)
config/factcheck.config.json    fact-check settings (API keys go in database/db.env)
```

To change the schema later, edit the numbered scripts (keeping them idempotent: `IF ... IS NULL CREATE`,
`ALTER TABLE ... ADD` guarded by a column check, `CREATE OR ALTER` for code), then run
`npm run db:build -- --bundle` and `npm run db:test`.

First real import: the nine mythology CSV files (1,360 rows) gave 274 distinct questions and 5 for review;
1,081 rows were duplicates, and 64 Greek questions took the clearer "in Greek mythology" wording.

Full import of 95 files (36,835 rows, about 5 minutes): 10,629 distinct questions are available and 38 are
held for review. 17,922 rows were repeats within the same file, 7,120 were already in the bank from another
file, 1,126 were near-duplicates rejected automatically, none were invalid, and 2,748 rows had their
"Name the ...?" wording repaired. More than half of the bank (6,104) is Math.

Performance check: 20,000 questions imported in five files of 4,000 took about 10 seconds per file including
near-duplicate checks; planning and exporting 30 five-question videos against that bank took about 40 seconds.
