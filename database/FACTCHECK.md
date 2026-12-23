# Fact checking

Questions are checked against free, open reference sources. It happens in two places:

1. **The question bank** (`npm run factcheck`): checks new questions, re-checks old ones, and lists unresolved
   questions in a review queue.
2. **Every quiz-set build** (`npm run db:export`): checks each question again with the options the video will
   show, so the answer is right on the day the set is built. A question that fails is swapped for another one.

## Sources

| Source | Used for | Key |
| --- | --- | --- |
| [Wikidata](https://www.wikidata.org) | Capitals, currencies, languages, countries of cities and islands, origins of dishes and breeds, highest points, chemical symbols and atomic numbers, authors, composers, painters, directors, release and birth years, discoverers and inventors, award winners (Oscars, Nobel, Ballon d'Or, Emmys ...), event winners (World Cups, Super Bowls, Grand Slam singles), which book or series a character is in, actors' roles, song performers | none |
| [MusicBrainz](https://musicbrainz.org) | Who recorded a song or released an album | none |
| [TMDb](https://www.themoviedb.org/settings/api) | Who plays a character in a film or TV series | free: `TMDB_API_KEY` |
| [OMDb](https://www.omdbapi.com/apikey.aspx) | Second opinion on film directors and release years | free: `OMDB_API_KEY` |
| [REST Countries](https://restcountries.com) | Second opinion on capitals, currencies and languages | optional: `RESTCOUNTRIES_API_KEY` (uses API v5; without a key the key-less v3.1 API is tried) |
| [Jolpica F1](https://github.com/jolpica/jolpica-f1) | Formula 1 champions and title counts | none |
| Worked out locally | Arithmetic, anagrams, missing-vowel puzzles | none |

Put keys in `database/db.env` (git-ignored) or the environment, never in the config file:

```ini
TMDB_API_KEY=...        # the v3 API key, or the v4 read access token
OMDB_API_KEY=...
RESTCOUNTRIES_API_KEY=...
```

Without TMDb and OMDb keys those questions fall back to Wikidata, which knows fewer actors' roles.

**No open source** covers chart positions (UK number ones, Christmas number ones, Billboard) or UK horse racing,
so those questions are marked `ManualCheck` (patterns and sub-categories are in `config/factcheck.config.json`).
Questions no rule recognises (definitions, translations, mythology, quotes, lyrics ...) are `Unsupported`: they
stay in the bank for future review. Additional rules can be added
in `scripts/factcheck/claims.ts`.

**Names shared by many things.** "The Kiss" is a Klimt painting, a Rodin sculpture and dozens of lesser works.
Wikidata lookups keep only the items actually called that name which have the fact asked about, and take the best
known one (most Wikipedia articles). An answer that fits another well-known namesake (Rodin's *The Kiss*) is
Verified; one that only fits an obscure namesake is Unconfirmed, never Verified. Answers also match common
country names ("China" for "People's Republic of China"), small spelling differences in long names, national
teams ("Germany men's national football team" = "Germany") and duos ("Gilbert and Sullivan" when the source names
Sullivan). The check that a wrong option is not also right uses exact matching only.

## Results

| Status | Meaning | In videos? |
| --- | --- | --- |
| `Verified` | Confirmed automatically or by a reviewer | Active questions only |
| `Unchecked` | No stored result, including after a dry run or a recheck request | Held |
| `Expired` | Manual approval has expired | Held |
| `Disputed` | A source disagrees with the answer or accepts a wrong option | Held |
| `Unconfirmed` | The source may be incomplete | Held |
| `NotFound` | The source returned no matching evidence | Held |
| `Unsupported` | No rule covers this question yet | Held |
| `ManualCheck` | A person needs to check the answer | Held |
| `SourceError` | The source was unavailable and no previous result exists | Held |

Run `npm run db:build` to upgrade an existing bank. No reimport is needed.
`npm run db:export -- --stock` shows counts by category and reason without planning a video.
`content.vQuestionReadiness` derives these labels from existing records. Pending duplicate reviews,
rejected and retired questions stay inactive even with a verified answer. Unchecked and Expired
are computed labels. The last recorded result and its history are preserved.

To revisit a question, use the review commands below or run `npm run factcheck -- --ids 812`
with its actual ID. Use `Correct` only after checking the answer. A saved verification makes
an active question eligible automatically. A source URL or an import flag alone cannot release it.

Every check is kept in `content.FactCheck` (source, link, what the source says, date, which video build it was
part of). The question itself holds the current result: `FactCheckStatusId`, `FactCheckedAt`, `FactCheckSource`.

**Time-sensitive** questions are ones whose answer can change: wording such as "current", "reigning", "latest",
"record", "all-time", "has won", "how many ... has", or "president of" (but not "first president of" or "was").
They are re-checked more often, and must be confirmed at build time. Set `content.Question.TimeSensitiveOverride`
to 1 or 0 to overrule the detection for one question.

## Checking the bank

```bash
npm run factcheck                                    # new questions, ones not checked for 180 days, time-sensitive ones
                                                     # not checked for 30 days, and ones whose source was down
npm run factcheck -- --category GEOGRAPHY --limit 500
npm run factcheck -- --only failed                   # Disputed / Unconfirmed / NotFound / SourceError again
npm run factcheck -- --only all --report out/factcheck/all.csv
npm run factcheck -- --ids 812,813 --dry-run         # check and print, save nothing
npm run factcheck -- --file question-import/new.csv  # check a file before importing it (no database needed)
```

The first run over the whole bank takes a while (Wikidata is asked about 2 questions a second, MusicBrainz 1);
answers are cached in `out/factcheck-cache` for 7 days (12 hours for time-sensitive ones), so re-runs and builds
are quick. `--file` exits with code 2 if anything is Disputed.

### Finding quick wins among Unsupported questions

```powershell
npm run factcheck -- --only unsupported --dry-run --report out/factcheck/unsupported-preview.csv
```

This mode always reads only, even if you omit `--dry-run`. It reads active, selectable questions whose
saved status is Unsupported, 4,000 rows at a time. It makes no web requests. Use `--category LANGUAGE`
or `--limit 5000` to narrow the scan. The limit counts questions scanned before matching.
The CSV contains only recognised questions. It includes the expected answer, rule and source.
The console lists the biggest unmatched topics to help decide which rules might be worth adding.

The local rules cover US postal abbreviations, the NATO and Greek alphabets, planet order, selected
moons and periodic table families, named SI units and some arithmetic. References are listed in
`scripts/factcheck/sources/reference.ts`. The answer must match the result calculated from the question.
Manual and time-sensitive checks take priority. Ambiguous reverse questions such as “The joule is the
SI unit of what quantity?” stay out of the preview because more than one answer is possible.

A Verified row in the preview is a candidate. The stored question stays held. After reviewing the
candidates, use the normal `npm run factcheck -- --ids 812,813` command with the actual selected IDs
to run the checks again and save their results. That command records every outcome for those IDs.
The same local rules run on ordinary bank checks and during video export. Confirm the resulting
counts with `npm run db:export -- --stock`.

### Releasing the first reviewed batch and sampling four topics

Run from the project root with the original `out/factcheck/unsupported-preview.csv` in place.

```powershell
npm exec --offline -- tsx scripts/factcheck/reviewed.ts --commit
npm run db:export -- --stock
```

Omit `--commit` to preview. This command is specific to the 181 approved questions. It checks a
fingerprint of the reviewed IDs, questions, answers and rules. The 17 periodic table questions with
options in the wording are excluded. Already verified and ready entries are skipped. Each remaining
entry must still be held as Unsupported and pass the same local check with its current options.
All new results are saved together through the usual fact-check history procedure. If a check fails,
the batch is rolled back. Rerunning after a successful save skips the saved rows.

After a successful preview or release, the script writes `out/factcheck/topic-sample.json` locally.
Use `--sample-only` on its own to refresh that file without the CSV or any database changes.
The sample takes up to 25 held Unsupported questions each from Books & Authors, Songs & Artists,
Films and TV Shows & Series. Its ordering is repeatable for an unchanged bank. Sampling never
changes verification. Keep both local files out of Git.

### Film evidence preview

```powershell
npm exec --offline -- tsx scripts/factcheck/film-preview.ts
```

This read-only experiment scans active, selectable **Film** questions marked Unsupported across
all subcategories. The script downloads a [fixed public catalogue](https://github.com/prust/wikipedia-movie-data/tree/cef043a7263498604cd4b26feb84af059a950391)
once (26 MB) and checks its SHA-256 hash. The npm flag prevents package downloads. The script
itself needs internet on the first run. Further runs use the copy under `out/factcheck`. No
question text or answers leave the machine. The catalogue mostly covers US films through 2023.

The search uses only question wording. If given a single year, it limits results to that year.
It weights uncommon words more heavily and skips ties, weak leads and close runners-up.
Only afterwards does it compare the leading title with the saved answer, ignoring case and
punctuation. It skips obvious duplicate options and manual or time-sensitive checks.

`scanned` counts questions read. `titleMatches` counts candidates, including partial evidence.
`included` counts the first 100 or fewer in `out/factcheck/film-review.json`, prioritising the
fewest unmatched search terms. The file contains local questions, options and reference extracts.
Keep it out of Git. Extracts are from Wikipedia contributors via the catalogue, with individual
article links for review ([CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/)).

Check the full wording and every option. A cast list cannot establish which actor played a role.
Even an empty `missing` list only means the search terms occurred somewhere in the record.
The preview never updates SQL, marks a result Verified or changes the video generator.

### First film review and a sample of the remaining matches

Keep the original `out/factcheck/film-review.json`. Running the original preview again without
arguments replaces it. The commands below preserve it and check its fingerprint before proceeding.

```powershell
npm exec --offline -- tsx scripts/factcheck/film-reviewed.ts
npm exec --offline -- tsx scripts/factcheck/film-preview.ts --sample-rest
```

The first command previews 94 recommendations from an AI-assisted review of the first 100
question-and-answer pairs. It lists the six wording issues left on hold. The original report had
no stored wrong options. Review generated options separately before publishing a quiz.

The second command is read-only. It saves `out/factcheck/film-sample.json` with up to 100
matches from outside the first report. A seeded shuffle by question ID makes the selection
independent of clue rank and repeatable for the same bank. The first report was selected for
high word overlap, so its approval rate cannot be applied to the rest.

Only run the following if you agree to record the recommendations as manual approvals under
your SQL login. The existing manual review validity period applies (default 3,650 days for
stable facts). Each history entry notes the AI-assisted review and reference link.

```powershell
npm exec --offline -- tsx scripts/factcheck/film-reviewed.ts --commit
npm run db:export -- --stock
```

Already-ready rows are skipped. Current wording, correct answer and options must match the
review. Pending entries must still be active, selectable, Unsupported and eligible for review.
The script uses the usual `Correct` decision in one transaction. A failed check or save rolls
back the batch. No other report can use these approvals.

### Random film sample and remaining candidates

Keep both original files, `film-review.json` and `film-sample.json`, in `out/factcheck`.
Use these commands from the repository root to preview the second review and export the rest.

```powershell
npm exec --offline -- tsx scripts/factcheck/film-reviewed.ts --sample
npm exec --offline -- tsx scripts/factcheck/film-preview.ts --remaining
```

These commands leave the database unchanged. The sample preview checks the exact 100 reviewed
rows, lists ten wording or evidence concerns and checks the other 90 against current records.
The export excludes both sets of 100 IDs, including those kept on hold. It works before or
after approval. It saves all other current matches in one local `out/factcheck/film-remaining.json`
with questions, answers, stored options, years and source links. It never releases those matches.
The original two reports are preserved. Avoid rerunning the earlier sampling commands, which
replace their output files.

If you accept the 90 recommendations as manual approvals, run the following. The same SQL
review period, audit trail, change checks and rollback rules as in the first review apply.
There were no stored wrong answers in the sample. Check the options generated for a video separately.

```powershell
npm exec --offline -- tsx scripts/factcheck/film-reviewed.ts --sample --commit
npm run db:export -- --stock
```

### Review the final film export

Keep the original `out/factcheck/film-remaining.json`. **Do not regenerate it.** Use
`film-reviewed.ts` for the following steps. Run this preview first.

```powershell
npm exec --offline -- tsx scripts/factcheck/film-reviewed.ts --remaining
```

The preview leaves SQL unchanged. It writes `out/factcheck/film-decisions.json` with all 1,250
recommendations, source links and reasons for the 120 holds. This is a local report. Editing it
does not change what gets approved. The recommendations cover the stored questions and answers.
There were no stored distractors. Check any later generated options separately.

These are AI-assisted recommendations from a review of the clues and film catalogue, with
additional checks against film articles, Academy records and other references. Some clues rely
on a single source. The title matcher alone cannot release anything. If you accept all 1,130
recommendations for approval, use the following commands.

```powershell
npm exec --offline -- tsx scripts/factcheck/film-reviewed.ts --remaining --commit
if ($LASTEXITCODE -eq 0) { npm run db:export -- --stock }
```

The script checks a SHA-256 fingerprint of all ordered input rows, including the options,
before connecting. It leaves exclusions untouched, skips already verified Ready records
and checks current SQL text, answers, options and eligibility before saving any approvals.
A mismatch or a failed save rolls back the batch. Each approval uses the existing manual
review procedure and expiry period. The preview and commit work offline apart from the SQL
connection. No new schema or API keys are needed.

### Books & Authors evidence preview

Run this from the repository root. It works independently of the film reviews.

```powershell
npm exec --offline -- tsx scripts/factcheck/book-preview.ts
```

The first run downloads the [CMU Book Summary Dataset](https://www.cs.cmu.edu/~dbamman/booksummaries.html)
once (17 MB) and verifies its SHA-256 checksum. Later runs reuse
`out/factcheck/booksummaries-25935561.tar.gz` locally. If a proxy blocks Node, you can save
[the same archive](https://www.cs.cmu.edu/~dbamman/data/booksummaries.tar.gz) at that path.
No API key or new package is needed. The scanner sends no questions or answers to web services.

The script reads active, selectable, Unsupported Literature questions in **Books & Authors**.
It skips manual checks, time-sensitive questions and those now covered by fixed reference rules.
The table shows how many were scanned, how many were skipped by those checks and how many
candidates were found by title or author. Unmatched rows are omitted.

The local `out/factcheck/book-review.json` contains all candidates, including question IDs,
wording, stored answers and options, catalogue metadata and article links. Keep the file
for review. Running the preview again replaces it. There is no approval switch or SQL write.

- Title searches use plot words, author clues and any recognised publication year.
  The `matched` list shows words from the plot. Common words have less weight.
- Author searches look for named works. The `sources` list includes only the works found.
  A question can mention additional works that still need checking.
- The stored answer must agree with the candidate after normalisation. Close title scores,
  conflicting author credits and matching distractors are excluded.

Check every clue, attribution, date and option before approving a question. A candidate can be
wrong even when its title matches. The 16,559 summaries come from a November 2012 Wikipedia
snapshot with Freebase metadata (CC BY-SA 3.0). Some entries lack publication dates or authors.
The links lead to current Wikipedia pages, which may have changed since the snapshot.

### Reviewing the 995 Books & Authors candidates

Keep the original `out/factcheck/book-review.json` from the scan of 4,953 questions.
The preview below leaves SQL unchanged. It checks the SHA-256 fingerprint of the ordered rows
including IDs, questions, answers, options and evidence. Running `book-preview.ts` again
would overwrite the original export.

```powershell
npm exec --offline -- tsx scripts/factcheck/book-reviewed.ts
```

Open `out/factcheck/book-decisions.json` to inspect the recommendations and links.
The AI-assisted review used the CMU catalogue and Wikipedia articles, with additional checks
for selected claims. These sources overlap. Some clues have only one source. The review covers
the question and answer, with no stored distractors. Check generated options separately.

The report lists 869 recommendations for approval and 126 holds with reasons.
It is for inspection only. Editing it will not change the approval list. If you agree with
the full set of recommendations for approval, run the following from the repository root.

```powershell
npm exec --offline -- tsx scripts/factcheck/book-reviewed.ts --commit
if ($LASTEXITCODE -eq 0) { npm run db:export -- --stock }
```

The same transaction checks apply as for the film batches. The command skips already verified
Ready questions, checks that the other candidates remain active, held and Unsupported in the
same topic and stops if wording, answers, options or eligibility changed. Excluded rows remain
untouched. A failed save rolls back the batch. Each approval uses the existing manual review
procedure, source notes and expiry settings. This command needs only local files and SQL Server.

### Songs & Artists evidence preview

Run this from the repository root. This preview is independent of the film and book reviews.

```powershell
npm exec --offline -- tsx scripts/factcheck/music-preview.ts
```

The first run downloads about 56 MB from a fixed revision of the
[UT Data archive](https://github.com/utdata/rwd-billboard-data/tree/33bcad25b595f350de82649675e3cc6e89b391c0).
It checks the SHA-256 of both files before use and keeps them in `out/factcheck`.
The files are [Hot 100 singles](https://raw.githubusercontent.com/utdata/rwd-billboard-data/33bcad25b595f350de82649675e3cc6e89b391c0/data-out/hot-100-current.csv)
as `hot-100-33bcad25.csv` and [Billboard 200 albums](https://raw.githubusercontent.com/utdata/rwd-billboard-data/33bcad25b595f350de82649675e3cc6e89b391c0/data-out/billboard-200-current.csv)
as `billboard-200-33bcad25.csv`. Subsequent runs use the cache. No API key is needed.
No questions or answers are sent to external services.

The scanner reads active, selectable, Unsupported Music questions in Songs & Artists.
It skips time-sensitive questions, manual checks and claims already covered by fixed rules.
It does not write to SQL. Rerunning it replaces `out/factcheck/music-review.json`.

- `scanned` counts the topic. `skipped` counts the eligibility exclusions above.
- `titles` and `artists` sum to `forReview`. Unmatched questions stay held.
- `otherCredits` counts a subset of those candidates where the clue also found different
  titles or performers. Check those for covers and ambiguity. Even a single match can be wrong.

The scanner finds credits from phrases in the question before comparing them with the stored
answer. It retains the full billing for collaborations. Each link points to a US chart week.
A year in a question restricts the search to appearances that year. A chart week can differ
from the release date. A position is for that week only. The archive starts in 1958 for
singles and 1967 for albums, and its maintainers document gaps and errors.

This is evidence of a title and performer association only. Before approval, check all clues,
options, release dates and any claims about lyrics, songwriting, chart achievements or other
countries against appropriate sources. The scanner has no approval switch.

### Reviewing the 986 Songs & Artists candidates

Keep the original `out/factcheck/music-review.json` from the scan of 4,068 questions.
Do not rerun `music-preview.ts` before signing off. The command below checks the SHA-256
fingerprint of the original ordered rows, including local IDs, wording, answers, options
and evidence. It rejects a different export, even one with the same number of rows.

```powershell
npm exec --offline -- tsx scripts/factcheck/music-reviewed.ts
```

This writes `out/factcheck/music-decisions.json` for inspection and rolls back the SQL
preview. It lists 898 recommendations for approval (467 titles and 431 performers)
and 88 holds with reasons. The 560 rows with other possible credits are included in the
986. The review considered the wording of each clue, including covers and collaborations.
No distractors were present. Check generated options separately.

This is an AI-assisted review. The charts support recording credits. Additional links
cover selected clues such as award dates and biographical details. Some details, including
lyric paraphrases, rely on judgement. The two archives share a Billboard source.
A comparison with the [second Hot 100 archive](https://github.com/mhollingshead/billboard-hot-100/tree/793c97c1df66c0a20c0ee1acc5b49d05372d0887)
found six one-place discrepancies. These have a `chartNote` in the report. The two
archives agree on the performer, title and week in each case. The disputed weekly
positions were excluded from the assessment.

Editing the decisions file cannot change what is approved. Only run this second command
if you accept all the proposed approvals.

```powershell
npm exec --offline -- tsx scripts/factcheck/music-reviewed.ts --commit
if ($LASTEXITCODE -eq 0) { npm run db:export -- --stock }
```

The transaction checks current wording, answers, options and topic, skips already verified
Ready rows and requires the rest to remain Held and Unsupported with no time-sensitive flag.
Changes that invalidate a candidate or a failed save abort the batch. Each approval uses
the existing manual resolution procedure, reference notes and expiry settings. Held exclusions
are untouched. Both commands use local files and SQL Server without new web requests.

### TV Shows & Series evidence preview

Run once from the repository root. This is a read-only preview with no approval switch.

```powershell
npm exec --offline -- tsx scripts/factcheck/tv-preview.ts
```

The scanner reads active, selectable, Unsupported Television questions in TV Shows & Series.
It skips time-sensitive items, existing fixed checks and manual checks, then closes SQL before
downloading data. No API key or additional package is required. npm's offline flag uses your
installed tools. The script itself uses the [TVmaze public API](https://www.tvmaze.com/api).

- The first run reads the show index until its documented 404, with a 500-page safety limit.
  It requests cast and crew for up to 600 distinct shows, prioritising titles shared by more
  eligible questions. A numeric show ID can reveal interest in that programme. Question text,
  answer strings, options and SQL IDs stay local.
- Allow roughly 10–25 minutes on a first run, depending on network speed and credit lookups.
  The script makes one request at a time, at most one per second. HTTP 429 triggers a pause of
  at least ten seconds before retry. There are at most two retries. A requested wait over a
  minute stops the run. Wait for that interval before rerunning the command.
- The existing cache under `out/factcheck-cache/tvmaze` lasts seven days by default. An
  interruption leaves the previous report intact. Rerun to reuse completed downloads.
  A successful scan replaces `out/factcheck/tv-review.json`. Keep that file for review.

`scanned` counts questions in the topic before eligibility checks. `skipped` counts those
excluded by those checks. `titles` and `people` add up to `forReview`. The remaining eligible
questions did not produce a candidate. `deferredLookups` counts programmes outside the
credit budget. All questions stay held.

For programme questions, the answer and options identify titles to examine. Credits need a
full name or a multiword role from the clue. The scanner also checks the latest listed episode
of an ended series, and independently ranks summaries by distinctive clue words across the
catalogue. For person questions it looks for a named show and a matching cast role or creator.
Check all clues, dates, remakes, options and the exact actor–role relationship before approval.
Cast lists may omit guest stars. A shared performer or plot detail alone cannot establish accuracy.

Programme data and links in the local report come from [TVmaze](https://www.tvmaze.com/)
under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The preview removes
HTML and selects relevant credits. Preserve attribution and observe ShareAlike if redistributing
adapted TVmaze data. The preview does not add these descriptions to published quizzes.

### Reviewing the 715 TV Shows & Series candidates

Use the original `out/factcheck/tv-review.json` from the scan of 1,996 questions. Rerunning
`tv-preview.ts` would replace that file. The review works offline against local SQL Server.

```powershell
npm exec --offline -- tsx scripts/factcheck/tv-reviewed.ts
```

This preview checks a SHA-256 fingerprint of the ordered rows, including IDs, wording, answers,
options and evidence. It writes `out/factcheck/tv-decisions.json` for inspection and rolls back
the SQL transaction. Its `rows` array includes 673 recommendations for approval (672 programme
titles and one creator) and 42 holds with reasons. Editing the decisions file cannot change the
approval list. The original scanner deferred 317 programme lookups. A programme can appear in multiple questions.

The AI-assisted review used TVmaze credits, descriptions and episode information. There are
additional article links for 228 rows, including some exclusions. Some details rely on judgement
and were not independently confirmed. No wrong options were stored in this export. Check generated
options separately. Keep the attribution and licence notice with the TVmaze material.

Only run the next command if you accept the full set of proposed approvals.

```powershell
npm exec --offline -- tsx scripts/factcheck/tv-reviewed.ts --commit
if ($LASTEXITCODE -eq 0) { npm run db:export -- --stock }
```

The transaction checks that each selected question still has its reviewed text, answer, options,
category and topic. It skips already verified Ready rows and requires the rest to remain Held and
Unsupported with no time-sensitive flag. A failed check or save rolls back the batch. The existing
manual resolution procedure records source links and applies its normal expiry. Excluded rows
remain untouched. No new TVmaze requests are needed for either command.

### Checking the remaining 317 TV programmes

Keep the original `out/factcheck/tv-review.json` and the TVmaze cache from the first scan.
Run this command with the flag, either before or after signing off the 715 candidates.

```powershell
npm exec --offline -- tsx scripts/factcheck/tv-preview.ts --remaining
```

This read-only pass checks the original report fingerprint and uses those 715 questions
to reconstruct the ranking alongside the other 1,280 eligible questions. It excludes
all 715 from the new report, including the 42 held for review. The original index and
first 600 credit records are read locally even if older than seven days. This keeps
competing titles and remakes in scope. If the expected counts differ or the original
cache is incomplete, the scan stops before requesting new credits.

Allow about 6–10 minutes for the 317 programmes at one request per second. New lookups
use the normal cache and retry policy. If interrupted, rerun with `--remaining` after
any requested wait. Only a completed run replaces `out/factcheck/tv-remaining.json`.
The report lists the programme IDs checked. Its `forReview` count is the number of new
question candidates. They remain held pending separate review.

### Reviewing the 137 follow-up TV candidates

Keep the completed `out/factcheck/tv-remaining.json`. Use the review command below
to preview the decisions offline. You can skip the catalogue scan.

```powershell
npm exec --offline -- tsx scripts/factcheck/tv-reviewed.ts --remaining
```

The command checks the fingerprint of the 137 ordered rows and writes
`out/factcheck/tv-remaining-decisions.json`. The preview rolls back the SQL transaction.
The file lists 124 recommended approvals and 13 holds with reasons. The AI-assisted
review used TVmaze evidence and linked Wikipedia articles for context. Some sources
explain why a clue needs revision. The export contained no wrong options, so check
any generated alternatives separately.

If you accept all 124 recommendations, keep `--remaining` and add `--commit`.

```powershell
npm exec --offline -- tsx scripts/factcheck/tv-reviewed.ts --remaining --commit
if ($LASTEXITCODE -eq 0) { npm run db:export -- --stock }
```

The same eligibility checks and rollback rules apply as for the first review. Held
questions stay untouched. Editing the decisions file cannot change which rows are
approved. Omitting `--remaining` selects the original 715-row review.

### Geography preview

From the project root run the read-only scan with no flags.

```powershell
npm exec --offline -- tsx scripts/factcheck/geography-preview.ts
```

The first run downloads a pinned 1.34 MB [world-cities CSV](https://github.com/datasets/world-cities/tree/0cd5d68d725cfa71e28a4eca4408e2fabd4a5b0e).
The npm flag prevents package installation. The script itself needs internet access
once, then reuses the checksum-checked copy in `out/factcheck`. It sends no question
data. No API key, schema change or YouTube call is involved.

The scan reads active, selectable Geography questions marked `Unsupported` across all
topics. It skips manual checks, time-sensitive rows and questions handled by existing
fixed references. It looks up the clue before comparing the answer and alternatives.
It replaces `out/factcheck/geography-review.json` only after a completed scan.

- `rows` contains unverified candidates with source links. Check the wording, answer,
  options and current names. The scan cannot establish uniqueness outside its sources.
- `breakdown` lists counts per topic. `scanned = skipped + forReview + unmatched`.
- `sample` shows up to five unmatched examples per topic, capped at 100 overall,
  starting with the largest unmatched groups. These are for planning future checks.

Country, nationality, capital, summit and internet code fields come from an
[archived World Factbook snapshot](https://github.com/factbook/factbook.json/tree/144d6977b2b01ac1cbd220de754c0a005616760b)
(public domain). Some records describe territories or historical arrangements.
State capitals and nicknames come from [50states](https://www.50states.com/nickname.htm).
The river table links selected city associations to individual Wikipedia articles.
A city may have several rivers. A name may refer to more than one city.
City and region evidence is adapted from [GeoNames](https://www.geonames.org/)
via datasets/world-cities, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The catalogue omits many smaller places. Conflicting countries or US states for
the same city name are excluded for the corresponding lookup. Nothing is approved
or made available to the quiz generator by this command.

### Reviewing the first Geography batch

Keep the original `out/factcheck/geography-review.json`. Preview the decisions first.

```powershell
npm exec --offline -- tsx scripts/factcheck/geography-reviewed.ts
```

This checks the fingerprint of the 227 ordered candidate rows and creates
`out/factcheck/geography-decisions.json`. The review recommends 210 approvals
(111 demonyms, 51 US state questions, 28 country names and 20 rivers) and
explains 17 holds. No wrong options were supplied. Check generated options
separately. The unmatched sample cannot enter this approval batch.

The preview rolls back. If you accept the recommendations, run the following.

```powershell
npm exec --offline -- tsx scripts/factcheck/geography-reviewed.ts --commit
if ($LASTEXITCODE -eq 0) { npm run db:export -- --stock }
```

Both commands rebuild the recommendations from the original candidate rows.
Editing the decisions file has no effect. The transaction verifies category,
topic, question, answer and options. It skips already verified Ready rows,
requires all other selected rows to remain Held and Unsupported, checks
time sensitivity and manual rules again, and rolls back on any mismatch.
Excluded questions stay unchanged.

### Geography follow-up

```powershell
npm exec --offline -- tsx scripts/factcheck/geography-preview.ts --follow-up
```

This independent offline scan writes only `out/factcheck/geography-follow-up.json`.
It checks additional capital prompts and country-to-continent questions against
archived World Factbook capitals and a selection from the
[UN M49 regional table](https://unstats.un.org/unsd/methodology/m49/overview/).
Country names are shortened for lookup. Northern America and selected Central
American countries use North America in the seven-continent convention.
The selection omits Oceania and many mixed or disputed cases. The report
contains leads for separate review and cannot be used for the first approval.

### Reviewing the Geography follow-up

Keep the original `out/factcheck/geography-follow-up.json` from the 207-row scan.
Preview its recommendations offline before approving anything.

```powershell
npm exec --offline -- tsx scripts/factcheck/geography-reviewed.ts --follow-up
```

This validates the fingerprint of the ordered candidates and writes
`out/factcheck/geography-follow-up-decisions.json`. The preview rolls back.
The review recommends 59 capitals and 142 continent answers under the
seven-continent convention. Central America is part of North America.
Six prompts need editing. Two lack an article, one needs the Swiss federal
city distinction and three reveal the answer. No wrong options were supplied.
Check generated alternatives separately.

If you accept the 201 recommendations, retain `--follow-up` when committing.

```powershell
npm exec --offline -- tsx scripts/factcheck/geography-reviewed.ts --follow-up --commit
if ($LASTEXITCODE -eq 0) { npm run db:export -- --stock }
```

The same transaction and eligibility checks apply as for the first Geography
batch. The original export controls the selection. The decisions file is only
a report. Omitting `--follow-up` selects the first batch and its separate holds.

### Science preview

Run this read-only preview from the project root.

```powershell
npm exec --offline -- tsx scripts/factcheck/science-preview.ts
```

The npm flag uses the installed tools. The script itself downloads one pinned
10.8 MB [Princeton WordNet 3.0 archive](https://github.com/nltk/nltk_data/tree/550b6625bcef1f2abff2ff770a5a0d272c9c6b2a/packages/corpora)
on first use. It checks the SHA-256 hash before reading the noun definitions
and licence. Later runs reuse `out/factcheck/wordnet-cbda5ea6.zip`. No API keys,
per-question requests, YouTube access or SQL changes are needed.

The preview reads active, selectable Science questions with a saved
`Unsupported` result in ID order. It skips time-sensitive rows, manual checks
and questions covered by the existing fixed reference rules. Only a completed
scan replaces `out/factcheck/science-review.json`.

- `references` counts candidates where the full question matches a supported
  pattern. The lookup uses the clue before comparing the stored answer and
  wrong options. Chemical symbols are case sensitive. Numeric subscripts and
  plain digits are equivalent. Some compounds have several formula conventions.
- `definitions` counts WordNet candidates. The search uses a unique synonym
  lookup or ranks noun definitions by shared clue words, weighting uncommon
  words more heavily. Ties and close scores are excluded. The report includes
  the noun offset, definition, matched and missing terms, and WordNet licence.
- `rows` contains both groups. Every candidate still needs review. Check the
  full question, units with several uses, ambiguous abbreviations and all
  alternatives. A matching dictionary entry can support only part of a clue.
- `breakdown` groups counts by topic. `sample` contains up to five unmatched
  examples per topic, capped at 100 in total, for planning further checks.

The compact reference table uses [PubChem](https://pubchem.ncbi.nlm.nih.gov/)
for elements and compounds, [NIST](https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-4-two-classes-si-units-and-si-prefixes)
for SI units, MedlinePlus for [word parts](https://medlineplus.gov/appendixa.html)
and [abbreviations](https://medlineplus.gov/appendixb.html), NASA planetary
fact pages and the Wikipedia lists of [constellations](https://en.wikipedia.org/wiki/IAU_designated_constellations)
and [spaceflight records](https://en.wikipedia.org/wiki/List_of_spaceflight_records).
Each candidate includes a source link. Preview results have no effect on quiz eligibility.

### First Science review

Keep the original `out/factcheck/science-review.json` until approval is complete.
Run the dry run first.

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts
```

The script checks the original 402 ordered candidates and their source and licence
against a SHA-256 fingerprint. It writes `out/factcheck/science-decisions.json`
with 366 recommendations for approval and 36 reasons for holding questions.
The reviewed export contained no wrong options. Check any generated options
separately. The sample and the decisions file cannot grant approval.

Review the decisions before running the following command. It records manual
approvals using the existing SQL procedure and its configured validity period.

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --commit
```

The script checks each selected question's category, topic, text, answer and
options against SQL. It skips matching Ready and Verified rows. The remaining
selected rows must still be Held and Unsupported and pass the offline eligibility
checks. A mismatch or a failed save rolls back the transaction. The 36 exclusions
stay available for future review.

### Additional element questions

```powershell
npm exec --offline -- tsx scripts/factcheck/science-preview.ts --follow-up
```

This separate read-only scan checks additional wordings for element names,
symbols and atomic numbers across Science using the local PubChem reference
table. It preserves symbol case and skips the dictionary download. Review new
candidates in `out/factcheck/science-follow-up.json`. This command leaves the
original review file in place.

### Approve the 37 element questions

Keep the original `science-follow-up.json`. Preview the recommendations first.

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --follow-up
```

The script checks the source and all 37 ordered candidates against the reviewed
fingerprint. Each symbol and atomic number was checked against
[PubChem](https://pubchem.ncbi.nlm.nih.gov/rest/pug/periodictable/JSON).
The [Royal Society of Chemistry](https://periodic-table.rsc.org/element/13/aluminium)
also confirms the UK spelling of aluminium. The report contained no wrong options.
The 100 unmatched examples are excluded. Check the recommendations in
`out/factcheck/science-follow-up-decisions.json` before committing. The same
eligibility checks and transaction safeguards apply as in the first review.

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --follow-up --commit
```

### Human Body and element wording trial

```powershell
npm exec --offline -- tsx scripts/factcheck/science-preview.ts --pilot
```

This read-only scan uses the original 402-row `out/factcheck/science-review.json`
to exclude the first review, including its 36 holds. It selects up to 150 eligible
Human Body questions at evenly spaced positions in ID order, without using the
answer to rank them. It also checks additional Elements clues such as
“The chemical symbol Ni stands for which element?” against the local table.
It makes no web requests. The resulting `out/factcheck/science-pilot.json`
keeps the sample and the symbol matches separate. Both still need review.

### Review the Science pilot

Keep the original `science-review.json` and `science-pilot.json` in
`out/factcheck`. Rerunning either export after approvals can replace the
reviewed question set. Preview with the approval command below.

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --pilot
```

The preview checks the fingerprint of both ordered arrays and the reviewed
decision table. It writes `out/factcheck/science-pilot-decisions.json` with
sources for the 108 recommended Human Body answers and reasons for the 42
holds. The 37 element pairs repeat facts from the previous approval in the
same direction. They are also excluded, bringing the total excluded to 79.
These are local review decisions. Their existing SQL status stays unchanged.
No wrong options were supplied. Check generated options separately.

After reviewing the recommendations, use the following command to record
manual approvals with the existing validity period and transaction checks.

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --pilot --commit
```

### Next Human Body sample

```powershell
npm exec --offline -- tsx scripts/factcheck/science-preview.ts --body
```

The read-only export takes up to 250 evenly spaced questions in ID order
from eligible Human Body records. It excludes the original Science review
and the whole pilot by ID, including holds. Review `out/factcheck/science-body.json`
separately. No questions from this file qualify for pilot approval.

### Approve the first 250-question Human Body review

Keep the original `science-review.json`, `science-pilot.json` and
`science-body.json` in `out/factcheck`. Repeating earlier exports after an
approval can change the set of questions. Run the read-only check first.

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --body
```

Review `out/factcheck/science-body-decisions.json`. It contains 185
recommendations with sources and 65 holds with reasons. The export included
no wrong options. Check generated alternatives separately. The ordered
questions and the decision table have separate SHA-256 fingerprints.
The dry run checks the selected rows against SQL and skips matching rows
that are already Ready and Verified. To record the manual approvals, run

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --body --commit
```

This uses the existing approval procedure and validity period. The 65
excluded records keep their current status. A change to a selected question
or a failure to record any approval causes a rollback.

### Second Human Body sample

```powershell
npm exec --offline -- tsx scripts/factcheck/science-preview.ts --body-2
```

This read-only command samples up to 250 more eligible questions across the
remaining Human Body IDs. It excludes all rows from the three earlier files
above, including holds. It writes `out/factcheck/science-body-2.json` for a
separate review and preserves the earlier exports.

### Second Human Body review and third sample

Keep `science-review.json`, `science-pilot.json`, `science-body.json` and
`science-body-2.json` in `out/factcheck`. Repeating earlier exports after
approvals can change the set of questions. Preview the second review with

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --body-2
```

Inspect `out/factcheck/science-body-2-decisions.json` for sources for the
159 proposed approvals and reasons for 91 holds. These include repeats of
previously reviewed facts. No wrong options were supplied. Check generated
alternatives separately. The preview and commit both check the original
ordered export and decision table against their own fingerprints. A different
250-row batch cannot use these decisions. To record the manual approvals, run

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --body-2 --commit
```

The existing transaction, eligibility checks and approval validity period apply.
The 91 excluded records keep their current SQL status. To sample up to 250
further questions in ID order, run

```powershell
npm exec --offline -- tsx scripts/factcheck/science-preview.ts --body-3
```

This read-only scan excludes all IDs from the four files listed above, including
holds. It writes `out/factcheck/science-body-3.json` for a separate review.

### Third Human Body review and fourth sample

Keep the original Science review, pilot and all three Human Body exports in
`out/factcheck`. Preview the decisions for the original `science-body-3.json` with

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --body-3
```

Check `out/factcheck/science-body-3-decisions.json` before committing. It lists
references for 141 recommended approvals and reasons for 109 holds, including
58 repeated or reversed facts. These are editorial decisions for this sample.
The review covers the questions and answers only. Check any generated
alternatives separately. To record the approvals, run

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --body-3 --commit
```

The usual fingerprint and eligibility checks apply. Held rows keep their
existing status. For a fresh sample of up to 250 questions, run

```powershell
npm exec --offline -- tsx scripts/factcheck/science-preview.ts --body-4
```

This read-only scan skips previously reviewed IDs, including holds, and
writes `out/factcheck/science-body-4.json`. Different IDs can still ask about
the same fact, so review the new sample for overlap.

### Fourth Human Body review and fifth sample

Keep the original Science review, pilot and all four Human Body exports in
`out/factcheck`. Preview the decisions for the original `science-body-4.json` with

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --body-4
```

Check `out/factcheck/science-body-4-decisions.json` before committing. It lists
references for 133 recommended approvals and reasons for 117 holds, including
73 repeated or reversed facts. These are editorial decisions for this sample.
The review covers the questions and answers only. Check any generated
alternatives separately. To record the approvals, run

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --body-4 --commit
```

The script checks the original export and the decision table before applying
the usual eligibility checks. Excluded rows keep their existing status. To
request a fresh sample of up to 250 questions, run

```powershell
npm exec --offline -- tsx scripts/factcheck/science-preview.ts --body-5
```

This read-only scan skips previously reviewed IDs, including holds, and
writes `out/factcheck/science-body-5.json`. Different IDs can still ask about
the same fact, so review the new sample for overlap.

### Fifth Human Body review

Keep the original `out/factcheck/science-body-5.json`. Run the preview and
inspect `out/factcheck/science-body-5-decisions.json` before approving.

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --body-5
```

The reviewed export contains 136 recommended approvals with sources and 114
holds with reasons. Of those holds, 79 repeat or reverse previously tested
facts. The review covers the questions and answers only. Check generated
alternatives separately. To record the approvals, run

```powershell
npm exec --offline -- tsx scripts/factcheck/science-reviewed.ts --body-5 --commit
```

Both commands check the export and decision fingerprints. The commit skips
already verified ready rows and leaves excluded records unchanged.

To continue Human Body, retain the original Science review, pilot and all
five Human Body exports. The following read-only scan excludes their IDs,
including holds, and writes up to 250 rows to `out/factcheck/science-body-6.json`.

```powershell
npm exec --offline -- tsx scripts/factcheck/science-preview.ts --body-6
```

### First sample for another category

To explore a category without an existing review, use its code from the stock
report. For example, this command creates `out/factcheck/category-sport.json`.

```powershell
npm exec --offline -- tsx scripts/factcheck/category-preview.ts --category SPORT
```

This command reads active selectable Unsupported rows, repeats the local
eligibility checks and samples up to 250 questions at evenly spaced positions
in ID order. It makes no SQL changes or online lookups. The sample includes
the topic, answer and existing alternatives for review. The first sample
does not exclude previous IDs. For categories registered in `category-decisions.ts`,
the command protects the original export. Use `--next` to exclude reviewed IDs.
For unregistered categories, running it again replaces the first sample.

### Mythology review 1

Keep the original `out/factcheck/category-mythology.json`. Preview with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category MYTHOLOGY
```

The first 250 questions have 200 recommended approvals and 50 holds, including
14 repeated or reversed facts. Inspect the sources and reasons in
`out/factcheck/category-mythology-decisions.json`. This output is for review
only. The recommendations cover questions and answers. Check generated
alternatives separately.

To record the recommended approvals after inspecting the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category MYTHOLOGY --commit
```

Both commands check the category, ordered export and decision fingerprints
and compare the selected rows with the current database. Commit skips
verified ready rows, leaves holds unchanged and records sources with each
new approval. A changed question or failed save aborts the transaction.

### Mythology review 2

Keep both original exports in `out/factcheck`. The first review remains the
default. To preview the second export, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category MYTHOLOGY --batch 2
```

This checks `category-mythology-2.json` against its own fingerprint and
decisions. Inspect `category-mythology-2-decisions.json` for the sources
behind 144 recommendations and the reasons for 106 holds. Of the holds,
49 revisit facts in the first review and seven repeat facts within this
sample. Row numbers in the reasons refer to positions in the named sample,
starting at 1. The review covers the questions and answers only.

To approve those recommendations after inspecting the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category MYTHOLOGY --batch 2 --commit
```

### Mythology review 3

Preview the third sample with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category MYTHOLOGY --batch 3
```

The command checks the ordered export and the decision file, then compares
the selected records with SQL Server. Inspect the references and reasons in
`out/factcheck/category-mythology-3-decisions.json`. The review recommends
133 approvals and 117 holds. Of the holds, 72 revisit earlier batches, 13
repeat facts within this sample and 32 need clarification or further evidence.
Row numbers refer to positions starting at 1 in the indicated export.
The review covers questions and answers only. Check any generated options
separately.

To approve the recommended questions after reviewing the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category MYTHOLOGY --batch 3 --commit
```

The command skips already verified ready questions. The 117 excluded records
retain their existing status.

### Mythology review 4

Preview the fourth sample with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category MYTHOLOGY --batch 4
```

The preview checks the original export, decisions and current SQL records.
Inspect the sources and reasons in `out/factcheck/category-mythology-4-decisions.json`.
The review recommends 118 approvals and 132 holds. Of the holds, 80 revisit
earlier batches, 12 repeat facts within this sample and 40 need clarification
or further evidence. Row numbers start at 1 in the indicated export.
The review covers the question and answer. Check generated choices separately.

To record the recommendations after inspecting the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category MYTHOLOGY --batch 4 --commit
```

The command skips already verified ready questions and leaves the 132
excluded records unchanged.

### Next Mythology sample

Keep `category-mythology.json`, `category-mythology-2.json`,
`category-mythology-3.json` and `category-mythology-4.json` in
`out/factcheck`. The read-only sampler checks all four files and excludes
all 1,000 reviewed IDs, including holds, before choosing up to 250 more
questions. Review these for different wordings of earlier facts.

```powershell
npm exec --offline -- tsx scripts/factcheck/category-preview.ts --category MYTHOLOGY --next
```

The command now writes `out/factcheck/category-mythology-5.json`.
Running it again refreshes that sample and preserves the four reviewed files.

### Hobbies & Pastimes review 1

Keep the original `out/factcheck/category-hobbies_pastimes.json`. To preview
the recommendations without changing SQL, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category HOBBIES_PASTIMES
```

Inspect `out/factcheck/category-hobbies_pastimes-decisions.json` for the
sources and reasons. The review recommends 177 approvals and 73 holds.
Nine holds repeat another fact in this sample and 64 need clearer wording
or stronger evidence. Row numbers start at 1. The sample contained no
answer choices. Check generated alternatives separately.

To approve the recommended questions after checking the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category HOBBIES_PASTIMES --commit
```

Both commands check the ordered export and decision fingerprints and
compare the selected records with the database. Commit skips already
verified ready rows and leaves all excluded records unchanged.

### Hobbies & Pastimes review 2

Keep both original exports in `out/factcheck`. Preview the second batch with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category HOBBIES_PASTIMES --batch 2
```

Inspect the evidence and hold reasons in
`out/factcheck/category-hobbies_pastimes-2-decisions.json`. Of the 250
questions, 175 are recommended for approval and 75 remain held. Fourteen
repeat facts from the first batch, seven repeat facts in this sample and
54 need clarification or stronger evidence. Row numbers start at 1.
The review covers the question and answer only. Check any generated
answer choices separately.

To record the recommendations after inspecting the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category HOBBIES_PASTIMES --batch 2 --commit
```

The command checks the second export and its decisions, checks the selected
database records, skips verified ready rows and leaves all holds unchanged.

### Hobbies & Pastimes review 3

Keep all three original exports in `out/factcheck`. Preview the third batch with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category HOBBIES_PASTIMES --batch 3
```

Inspect the sources and reasons in
`out/factcheck/category-hobbies_pastimes-3-decisions.json`. Of 250 questions,
151 are recommended for approval. Of the 99 holds, 13 revisit the first batch,
15 revisit the second, 10 repeat clues in this sample and 61 need clarification
or stronger evidence. Row numbers start at 1. Both versions of the sticker
count (37 and 60) and the dice bubble (179 and 236) remain held.

The review covers the question and answer. Check any generated choices
separately. After reviewing the preview, record the approvals with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category HOBBIES_PASTIMES --batch 3 --commit
```

The command checks the original export, decisions and selected database
records. It skips verified ready rows and leaves all holds unchanged.

### Hobbies & Pastimes review 4

Keep the four original exports in `out/factcheck`. Preview the fourth batch with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category HOBBIES_PASTIMES --batch 4
```

Inspect the sources and reasons in
`out/factcheck/category-hobbies_pastimes-4-decisions.json`. Of 250 questions,
140 are recommended for approval and 110 stay held. The holds include 45 facts
from previous samples (16, 16 and 13 respectively), eight repeats within this
sample and 57 other issues. For example, row 40 overlooks duplicate letters in
Wordle and row 66 dates a 2014 promotion to 2016. Row numbers start at 1.
The export contained no alternative answers. Check generated choices separately.

To apply the approvals after checking the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category HOBBIES_PASTIMES --batch 4 --commit
```

The command checks the original export, decisions and selected database
records. It skips verified ready rows and leaves all holds unchanged.

### Next Hobbies & Pastimes sample

To sample up to 250 more questions, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-preview.ts --category HOBBIES_PASTIMES --next
```

The read-only scan checks `category-hobbies_pastimes.json` and the files
ending in `-2.json`, `-3.json` and `-4.json` in `out/factcheck`. It excludes
all 1,000 reviewed IDs, including holds, and writes
`category-hobbies_pastimes-5.json` in the same folder. Rerunning the scan
refreshes the fifth file. Compare clues across samples to catch facts that
recur under different IDs.

### Technology review 1

Keep the original `out/factcheck/category-technology.json`. Preview the review with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY
```

The first 250 questions have 199 recommended approvals and 51 holds.
Seven holds repeat facts in this sample. The other 44 need clarification,
updated wording or stronger evidence. For example, row 136 dates the
phonograph patent to the demonstration year. [US patent 200521](https://patents.google.com/patent/US200521A/en)
was granted on 19 February 1878.

Check `out/factcheck/category-technology-decisions.json` for the sources
and reasons. Positions start at 1. This review covers questions and answers
only. Check any generated choices separately. To record the approvals, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --commit
```

The command checks the original export, decisions and selected database
records before saving. It skips verified ready rows and leaves all holds unchanged.

### Technology review 2

Keep both original exports in `out/factcheck`. Preview the second batch with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --batch 2
```

Inspect the sources and reasons in
`out/factcheck/category-technology-2-decisions.json`. Of 250 questions,
186 are recommended for approval. Of the 64 holds, 13 repeat facts from
batch 1, four repeat facts within batch 2 and 47 need clarification,
corrections or stronger evidence. Positions start at 1.

Row 191 correctly dates the invention of the phonograph to 1877. The
question about the patent date in batch 1 remains held. This export
contained no alternative answers. Check generated choices separately.

To record the approvals after checking the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --batch 2 --commit
```

The command checks the original export, decisions and selected database
records. It skips verified ready rows and leaves all holds unchanged.

### Technology review 3

Keep the three original exports in `out/factcheck`. Preview batch 3 with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --batch 3
```

Inspect `out/factcheck/category-technology-3-decisions.json` for the sources
and reasons. The review recommends approving 185 of 250 questions. Of the
65 holds, nine revisit batch 1, eleven revisit batch 2, three repeat facts
within this sample and 42 need clarification, corrections or stronger evidence.
Positions start at 1.

For example, row 114 needs a unit convention. [NIST](https://physics.nist.gov/cuu/Units/binary.html)
distinguishes a kibibyte (1,024 bytes) from a kilobyte (1,000 bytes).
Row 244 describes an aileron roll. Row 245 asks about the barrel roll
performed by Tex Johnston and can be used independently.

The sample contained no alternative answers. Check generated choices
separately. To record the approvals after checking the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --batch 3 --commit
```

The command checks the original export, decisions and selected database
records. It skips verified ready rows and leaves all holds unchanged.

### Technology review 4

Keep the four original Technology exports in `out/factcheck`. Preview the
decisions for `category-technology-4.json` before saving anything to SQL.

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --batch 4
```

The review recommends 174 of 250 questions. Of the 76 holds, 24 repeat
facts (seven from batch 1, three from batch 2, eight from batch 3 and six
within batch 4). The other 52 need clarification, correction or stronger
evidence. Row numbers start at 1. For example, row 8 permits both Fairchild
Semiconductor and Intel. Row 209 conflates [engine knock](https://en.wikipedia.org/wiki/Engine_knocking)
with pre-ignition.

Inspect the links and reasons in `out/factcheck/category-technology-4-decisions.json`.
The sample had no alternative answers. Check generated options separately.
To save the approvals after checking the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --batch 4 --commit
```

The command checks the original export, decisions and selected database
records. It skips verified ready rows and leaves all holds unchanged.

### Technology review 5

Keep all five original Technology exports in `out/factcheck`. Preview batch 5 with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --batch 5
```

The review recommends 165 of 250 questions. Of the 85 holds, 36 repeat
facts (eight from batch 1, six from batch 2, nine each from batches 3 and
4, and four within batch 5). The other 49 need clarification, correction
or stronger evidence. Row numbers start at 1.

For example, row 36 confuses [Rotheim's 1926 application](https://en.wikipedia.org/wiki/Erik_Rotheim)
with the 1929 patent grant. Rows 81, 90 and 106 all repeat the catalytic
converter question from batch 3 row 80.

Inspect the links and reasons in `out/factcheck/category-technology-5-decisions.json`.
These recommendations cover the question and answer only. Check generated
choices separately. To save the approvals after reviewing the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --batch 5 --commit
```

The command checks the original export, decisions and selected database
records. It skips verified ready rows and leaves all holds unchanged.

### Technology review 6

Keep the six original Technology exports in `out/factcheck`. Preview batch 6 with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --batch 6
```

Inspect `out/factcheck/category-technology-6-decisions.json` for the source
links and hold reasons. The review recommends 164 of 250 questions. Of the
86 holds, 39 repeat earlier batches, five repeat this sample and 42 need
correction, clarification or more evidence. Row numbers start at 1.

For example, row 7 describes cloud storage. Row 43 also fits the
[Cherry MX Green](https://www.cherry.de/en-gb/product/mx-green).
Row 214 asks for Bill Lear but supplies the brand Learjet.

The sample contained no alternative answers. Check generated choices
separately. To save the approvals after checking the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category TECHNOLOGY --batch 6 --commit
```

The command checks the original export, decisions and selected database
records. It skips verified ready rows and leaves all holds unchanged.

### Next Technology sample

To sample up to 250 more questions without changing SQL, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-preview.ts --category TECHNOLOGY --next
```

The scan checks `category-technology.json` and files `category-technology-2.json`
through `category-technology-6.json` in `out/factcheck`. It excludes all 1,500
reviewed IDs, including holds, and writes `category-technology-7.json` in
the same folder. Running the scan again refreshes the seventh file. Compare
new questions with earlier batches to catch repeat facts with different IDs.

### General Knowledge review 1

Keep the original `out/factcheck/category-general_knowledge.json`. Preview the
recommendations without saving anything to SQL.

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 1
```

Inspect `out/factcheck/category-general_knowledge-decisions.json` for sources
and hold reasons. The review recommends 203 of 250 questions. Five of the 47
holds repeat earlier clues, including four from Technology or Hobbies & Pastimes.
The other 42 need a correction, clearer wording or more evidence. For example,
row 127 asks for a First Lady but gives her dog's name. Row 150 omits
“readiness” from the [expansion of DEFCON](https://en.wikipedia.org/wiki/DEFCON).

The sample contained no alternative answers. Check generated choices separately.
To approve the recommended questions after checking the preview, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 1 --commit
```

The command checks the original export, decisions and selected database records.
It skips verified ready rows and leaves all holds unchanged.

### General Knowledge review 2

Keep both original files, `category-general_knowledge.json` and
`category-general_knowledge-2.json`, in `out/factcheck`. Preview batch 2 with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 2
```

Inspect `out/factcheck/category-general_knowledge-2-decisions.json` for sources
and hold reasons. The review recommends 196 of 250 questions. Eight of the
54 holds repeat earlier facts, including one within this sample. The other
46 need correction, clarification or stronger evidence.

For example, row 54 describes the original use of
[Kleenex](https://en.wikipedia.org/wiki/Kleenex) incorrectly. It was first
marketed for removing cold cream. Row 189 uses a subdivision of the
[Chilean peso](https://en.wikipedia.org/wiki/Chilean_peso) discontinued in 1996.

The sample contained no alternative answers. Check generated choices separately.
After checking the preview, save the recommended approvals with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 2 --commit
```

The command checks the batch 2 export, decisions and selected database records.
It skips verified ready rows and leaves all holds unchanged.

### General Knowledge review 3

Keep all three original exports in `out/factcheck`. The third review uses
`category-general_knowledge-3.json`. Run the preview before approving it.

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 3
```

Inspect `out/factcheck/category-general_knowledge-3-decisions.json` for the
references and hold reasons. This review recommends 189 of 250 questions.
Of the 61 holds, 11 repeat earlier batches, two repeat this sample and 48
need correction, clarification or stronger evidence.

For example, row 122 confuses the 1971 founding of
[Federal Express](https://en.wikipedia.org/wiki/FedEx) with the start of
operations in 1973. Row 209 allows both seal and whale as answers for the
fuel used in a [qulliq](https://en.wikipedia.org/wiki/Qulliq).

The sample contained no alternative answers. Check generated choices separately.
After checking the preview, save the recommended approvals with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 3 --commit
```

The command checks the batch 3 export, decisions and selected database records.
It skips verified ready rows and leaves all holds unchanged.

### General Knowledge review 4

Keep all four original exports in `out/factcheck`. The fourth review uses
`category-general_knowledge-4.json`. Run the preview before approving it.

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 4
```

Inspect `out/factcheck/category-general_knowledge-4-decisions.json` for the
references and hold reasons. This review recommends 189 of 250 questions.
Of the 61 holds, 18 repeat earlier batches, two repeat this sample and 41
need correction, clarification or stronger evidence.

Row 39 lists six official languages shared by the United Nations and the
[World Health Organization](https://www.who.int/about/policies/multilingualism).
Row 185 confuses [Rand McNally's](https://en.wikipedia.org/wiki/Rand_McNally)
1856 founding with its early map publishing in the 1870s.
Row 208 uses the former name of [Princeton's public affairs school](https://en.wikipedia.org/wiki/Princeton_School_of_Public_and_International_Affairs),
which changed in 2020.

The sample contained no alternative answers. Check generated choices separately.
After checking the preview, save the recommended approvals with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 4 --commit
```

The command checks the batch 4 export, decisions and selected database records.
It skips verified ready rows and leaves all holds unchanged.

### General Knowledge review 5

Keep all five original exports in `out/factcheck`. The fifth review uses
`category-general_knowledge-5.json`. Run the preview before approving it.

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 5
```

Inspect `out/factcheck/category-general_knowledge-5-decisions.json` for the
references and hold reasons. This review recommends 180 of 250 questions.
Of the 70 holds, 17 repeat earlier batches, four repeat this sample and 49
need clarification, correction or stronger evidence.

Row 71 gives the model year as the launch year. The
[1967 Mercury Cougar](https://en.wikipedia.org/wiki/Mercury_Cougar) went
on sale in September 1966. Row 169 gives the wrong name for a co-founder.
[U-Haul's history](https://www.uhaul.com/About/History/) identifies L.S. Shoen
and Anna Mary Carty Shoen.

The sample contained no alternative answers. Check generated choices separately.
After checking the preview, save the recommended approvals with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 5 --commit
```

The command checks the batch 5 export, decisions and selected database records.
It skips verified ready rows and leaves all holds unchanged.

### General Knowledge review 6

Keep all six original exports in `out/factcheck`. The sixth review uses
`category-general_knowledge-6.json`. Run the preview before approving it.

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 6
```

Inspect `out/factcheck/category-general_knowledge-6-decisions.json` for the
references and hold reasons. This review recommends 178 of 250 questions.
Of the 72 holds, 26 repeat earlier batches, one repeats this sample and 45
need editing, correction or stronger evidence.

Row 126 gives the wrong initials for [Charles Browne Fleet](https://en.wikipedia.org/wiki/Charles_Browne_Fleet).
Row 135 mixes up the 1932 design work with the first lighter produced in 1933.
[Zippo's history](https://www.zippo.com/pages/then-now) also supports the
separate question in row 185 about the sound of the lighter.

The sample contained no alternative answers. Check generated choices separately.
After checking the preview, save the recommended approvals with

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category GENERAL_KNOWLEDGE --batch 6 --commit
```

The command checks the batch 6 export, decisions and selected database records.
It skips verified ready rows and leaves all holds unchanged.

### Next General Knowledge sample

To sample up to 250 more questions without changing SQL, run

```powershell
npm exec --offline -- tsx scripts/factcheck/category-preview.ts --category GENERAL_KNOWLEDGE --next
```

The scan checks the six original exports in `out/factcheck`, from
`category-general_knowledge.json` through `category-general_knowledge-6.json`.
It excludes all 1,500 reviewed IDs, including holds, and writes
`category-general_knowledge-7.json` in the same folder. Running the scan
again before the seventh review refreshes that file. Check the new sample
for repeated facts under different IDs.

### History reviews 1 to 7

Keep all seven original exports in `out/factcheck`. Each review checks the category,
ordered rows and corresponding decision file before consulting SQL Server.

| Batch | Original export | Recommended | Held |
| --- | --- | ---: | ---: |
| 1 | `category-history.json` | 203 | 47 |
| 2 | `category-history-2.json` | 195 | 55 |
| 3 | `category-history-3.json` | 205 | 45 |
| 4 | `category-history-4.json` | 191 | 59 |
| 5 | `category-history-5.json` | 191 | 59 |
| 6 | `category-history-6.json` | 190 | 60 |
| 7 | `category-history-7.json` | 181 | 69 |

Batch 7 holds 14 overlaps with category reviews, two overlaps with YouTube
inputs and 53 questions with other issues. For example, Trappists practise
silence without taking a vow of silence. The review covers questions and
answers only. Check generated options separately.

Preview batch 7 and inspect `out/factcheck/category-history-7-decisions.json`.
To preview an earlier batch, replace 7 with its batch number.

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category HISTORY --batch 7
```

After reviewing the recommendations, apply them and sample the next questions.

```powershell
npm exec --offline -- tsx scripts/factcheck/category-reviewed.ts --category HISTORY --batch 7 --commit
if ($LASTEXITCODE -eq 0) { npm exec --offline -- tsx scripts/factcheck/category-preview.ts --category HISTORY --next }
```

The next sample skips all 1,750 reviewed IDs, including held questions, and
writes `out/factcheck/category-history-8.json`. Keep all seven original exports
because `--next` reads them to exclude previous IDs.

### YouTube batch reports

Run `npm run factcheck -- --youtube-batch <export-uuid> --only unchecked --dry-run --report out/youtube/check.csv`
with the export UUID from `npm run youtube:status -- --report`. This selects only questions inserted by that
export. It skips duplicates that matched an earlier import. The dry run leaves SQL unchanged.

The extra `video_id` and `import_source_url` columns identify the original video and the reference supplied
at import. A reviewer can follow that reference even for an Unsupported question. The checker does not fetch
or score the imported link. Its own result is in `status` and its evidence link, if available, is in `source_url`.
A missing cast credit can mean the source has incomplete role data. Check the credits before editing an answer.

### Reviewing

```sql
SELECT TOP (50) * FROM content.vFactCheckQueue ORDER BY Priority, Category, QuestionId;   -- what to look at, with the source's answer and a link
SELECT * FROM content.vFactCheckSummary;                             -- progress per category
SELECT * FROM content.vFactCheckHistory WHERE QuestionId = 812 ORDER BY CheckedAt DESC;

EXEC content.usp_ResolveFactCheck @QuestionId = 812, @Decision = 'Correct', @Notes = N'Wikidata is out of date';
EXEC content.usp_ResolveFactCheck 813, 'ChangeAnswer', @NewAnswer = N'Canberra';
EXEC content.usp_ResolveFactCheck 814, 'Retire';
EXEC content.usp_ResolveFactCheck 815, 'Recheck';     -- forget the result; the next run checks it again
```

`Correct` means the question is right: later automatic disagreements are logged but not applied for 10 years, or
90 days for a time-sensitive question (settings `FactCheckManualDays`, `FactCheckManualDaysTimeSensitive`, or
pass `@ValidDays`). `ChangeAnswer` is refused for a question already in a rendered or published video (retire it
instead); planned videos with the question get their options refreshed.

## At build time

The planner and replacements select only Ready questions, including donors for extra options.
The usual cooldown and category rules still apply. The default build rechecks each answer and
the displayed options. It tries replacements for questions that fail and cancels a planned video
if it runs out of replacements. A source outage can fall back to a recent verified result or a
valid manual approval. An outage cannot verify an unchecked question.

The SQL export procedure checks eligibility again for existing plans and re-exports.
`warn` and `off` control live checking only. Neither bypasses the stored verification requirement.
The old `FactCheckBlockDisputed` setting has no effect. Review or replace held questions before
exporting again. Previously written files and standalone JSON render jobs are independent of SQL.
Regenerate old manifests before using them for new production.

```bash
npm run db:export -- --start 2026-12-14 --days 7 --per-day 3                     # configured mode (enforce)
npm run db:export -- --start 2026-12-14 --days 7 --per-day 3 --factcheck warn    # report only
npm run db:export -- --start 2026-12-14 --days 7 --per-day 3 --no-factcheck
```

### Settings (`config/factcheck.config.json`)

| Setting | Default | |
| --- | --- | --- |
| `build.mode` | `enforce` | `enforce`, `warn` (report only) or `off` |
| `build.onFail` | `swap` | `swap` the question, `skip` (cancel the video) or `fail` (stop the export) |
| `build.onSourceError` | `use-last-result` | or `swap` |
| `build.staleAfterDays` | `30` | how old a last result may be when a source is down |
| `build.checkWrongOptions` | `true` | replace wrong options that are also right |
| `sources.*.enabled`, `requestsPerSecond` | | turn a source off, or slow it down |
| `cacheDays`, `timeSensitiveCacheHours` | 7, 12 | how long answers are cached |
| `requestTimeoutMs`, `retries`, `circuitBreakerFailures` | 15000, 3, 5 | after 5 failures in a row a source counts as down for the rest of the run, so an outage costs seconds |
| `manualCheckPatterns`, `timeSensitivePatterns` | | regular expressions on the question text |

`FACTCHECK_OFFLINE=1` (or `npm run factcheck -- --offline`) runs only the local checks; every web source reports
`SourceError`. The database tests use it so they never depend on the network.

## Tests

```bash
npm run factcheck:test     # matching, question recognition, local checks, sources against recorded responses, build rules
npm run db:test            # includes the bank check, review decisions and build-time swaps against a real SQL Server
```
