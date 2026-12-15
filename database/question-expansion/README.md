# QuizBlitz question bank expansion (to ~25k)

22 CSV files in the standard import layout (`id, question, answer, category, sub_category, difficulty, question_type, is_trap, source`). The `source` column is extra: the ingest ignores it with a warning, so it is only here to keep a record of where each question came from.

Load them with:

```
npm run db:ingest -- /mnt/project-files/question-import/expansion --create-categories --report expansion-report.json
```

## Result in a test database

I tested this on a fresh SQL Server 2022 copy of the bank, loaded from the current project CSVs and uploads:

- Before: 10,650 usable questions (Active or PendingReview)
- After: 25,592 usable questions. 14,827 were added as Active and 115 are held in the review queue (`content.vReviewQueue`)
- About 560 rows were rejected as exact or near duplicates of questions already in the bank. That is expected and harmless.

Per-category numbers are in `category_totals.csv`.

Most of the review queue is false positives. Questions built from the same template (for example "Who won the women's singles title at Wimbledon in 2002?" and the same question for 2007) look similar to the checker even though they have different answers. About ten are real near-duplicates of older questions, such as "main ingredient of polenta" and "absolute zero in Celsius". Those can be rejected in review.

## Sources and licences

- **Question wording is original.** I wrote every question from my own knowledge and checked it against standard reference facts. No wording was copied from quiz sites or question datasets.
- **Periodic table data** (element names, symbols and atomic numbers in `science_expansion.csv`) came from the Bowserinator *Periodic-Table-JSON* dataset (CC BY-SA 3.0). Those rows are tagged with that source.
- **Country data** (names, capitals, currencies and continents used in the geography, wordplay and currency questions) came from the *annexare/Countries* dataset (MIT licence).
- I left out time-sensitive facts on purpose, such as "current champion" and "most titles so far". Year-indexed results stop at 2024/2025.

## Generators

This folder holds the Python scripts that produce each CSV. `qlib.py` is the shared writer. You can re-run any script from this folder, for example `python3 music.py`, after editing its tables. Set `QUIZ_EXPANSION_OUT` to write somewhere other than this folder.

## Mintaka (Amazon Science, CC BY 4.0)

`mintaka.py` turns the [Mintaka](https://github.com/amazon-science/mintaka) question set into import CSVs:

```
git clone --depth 1 https://github.com/amazon-science/mintaka
python3 mintaka.py mintaka/data out/mintaka
npm run db:ingest -- out/mintaka
```

Unlike the files above, these questions use Mintaka's own (crowd-written) wording, lightly tidied. The licence
allows that with credit: every row's `source` column names Mintaka and CC BY 4.0, and public credits should
include a line such as "Some questions adapted from Mintaka (Amazon Science), CC BY 4.0."

8,005 of the 20,000 questions are kept. Yes/no, count, "which one did NOT", multi-answer and time-sensitive
questions are left out (the script writes `mintaka_dropped.csv` with the reason for each). Comparison questions
keep the other name as a wrong answer. Difficulty is estimated. Mintaka has some wrong answers, so run
`npm run factcheck` after importing.

## OpenTriviaQA (facts only, new wording)

[OpenTriviaQA](https://github.com/uberspot/OpenTriviaQA) (CC BY-SA 4.0, also on Hugging Face as kth8/OpenTriviaQA)
has about 49,700 multiple-choice questions, but where they originally came from is unclear. So it is used only as
a source of facts: every question is newly written from the fact (subject and answer), and none of the original
wording or wrong answers is kept. `opentriviaqa.py` does it in three steps:

```
git clone --depth 1 https://github.com/uberspot/OpenTriviaQA
python3 opentriviaqa.py prepare OpenTriviaQA/categories <folder with the bank's CSVs> work/
#   rewrite each work/facts_NN.tsv with Claude, following REWRITE_BRIEF.md -> rewrite TSVs
python3 opentriviaqa.py build work/ <folder with the bank's CSVs> out/opentriviaqa <rewrite TSVs...>
npm run db:ingest -- out/opentriviaqa
```

`prepare` drops true/false, "all/none of these", picture/audio, "which is NOT", count and time-sensitive items,
long answers, and facts the bank already has (27,856 facts left). The rewrite drops facts that look wrong, out of
date, ambiguous, need the options or are too obscure. `build` rejects any rewrite that still shares a 5-word run
(outside names and titles) with the original or gives the answer away, and dedupes against the bank and itself.
Result: 16,283 questions in 18 categories, difficulty estimated 1-4, no wrong answers (topped up when a video is
planned). The original questions stay only in the internal working files; the CSVs carry a ref (`otqa-<source
category>-<hash>`) and a `source` credit. Run `npm run factcheck` after importing, as the source has some errors.

## Open Trivia DB (facts only, new wording)

[Open Trivia DB](https://opentdb.com) (CC BY-SA 4.0) has about 5,300 verified, user-submitted questions rated easy,
medium or hard. It gets the same facts-only treatment as OpenTriviaQA, so the share-alike terms don't attach to the
new questions. `opentdb.py` reuses the OpenTriviaQA screening, rewrite brief and checks:

```
python3 opentdb_download.py opentdb_all.json      # about 12 minutes; re-run to resume if it stops
python3 opentdb.py prepare opentdb_all.json <folder with the bank's CSVs, incl. Mintaka and OpenTriviaQA> work/
#   rewrite each work/facts_NN.tsv with Claude, following REWRITE_BRIEF.md; difficulty must stay in the source band
python3 opentdb.py build work/ <folder with the bank's CSVs> out/opentdb <rewrite TSVs...>
npm run db:ingest -- out/opentdb
```

Difficulty follows the source rating: easy -> 1 or 2, medium -> 2 or 3, hard -> 3 or 4. Result: 1,590 questions in
18 categories (about a third Entertainment, mostly video games and anime). Rows carry a ref (`otdb-<hash>`) and a
`source` credit. Run `npm run factcheck` after importing.

## TV quiz clue archive (facts only, new wording, batches of 50,000)

The [jwolle1/jeopardy_clue_dataset](https://github.com/jwolle1/jeopardy_clue_dataset) archive has about 544,000 clues
from a long-running US TV quiz (seasons 1-42, kids and teen weeks included), each with its dollar value and round. The
data belongs to the show's producers and the dataset asks not to be used for a public product, so it is used **only as a
source of facts**: every question is written afresh, no clue wording is kept, and no show name or branding appears in
questions or credits. `jeopardy.py` works through the archive 50,000 clues at a time:

```
git clone --depth 1 https://github.com/jwolle1/jeopardy_clue_dataset
python3 jeopardy.py prepare jeopardy_clue_dataset/combined_season1-42.tsv <folder with every imported CSV> work/ 1
#   rewrite each work/facts_NN.tsv with Claude, following REWRITE_BRIEF.md and then JEOPARDY_BRIEF.md
python3 jeopardy.py build work/ <folder with every imported CSV> out/jeopardy-b01 <rewrite TSVs...>
npm run db:ingest -- out/jeopardy-b01 --create-categories
```

The last argument of `prepare` is the batch number (batch 2 = clues 50,001-100,000, and so on). For later batches, put
the earlier batches' CSVs in the bank folder so facts are not repeated. `prepare` drops wordplay and news categories
(rhymes, letters, "before & after", current events...), media clues, time-sensitive and long-answer clues, duplicates and
facts the bank already has. Each fact gets a difficulty band from its board position (row 1-2 of the first round -> 1-2,
rows 3-5 and the first two rows of the second round -> 2-3, the rest and final clues -> 3-4, one step easier for kids and
teen weeks); the rewrite picks a difficulty inside the band or one step easier. `build` applies the same checks as
OpenTriviaQA (5-word run shared with the clue, answer given away, dedupe against the bank and itself) and writes
`jeo_bNN_<category>.csv` plus `jeo_bNN_dropped.csv`.

Batch 1 (episodes 1984-1989): 19,599 questions in 18 categories from 50,000 clues. Test load on top of the full bank:
19,560 added, 35 held for review, 4 duplicates, 0 invalid. Run `npm run factcheck` after importing.

Batch 2 (episodes 1989-1993): 17,547 questions from the next 50,000 clues, deduped against the bank and batch 1. Test
load on top of the full bank and batch 1: 17,498 added, 47 held for review, 2 duplicates, 0 invalid.

Batch 3 (episodes 1993-1997): 13,363 questions from the next 50,000 clues, deduped against the bank and batches 1-2. The
rewrite was stricter about general-audience appeal from this batch on (see JEOPARDY_BRIEF.md). Test load on top of the
full bank and batches 1-2: 13,319 added, 41 held for review, 3 duplicates, 0 invalid.

Batch 4 (episodes 1997-2000): 9,879 questions from the next 50,000 clues, deduped against the bank and batches 1-3
(15,202 facts were already in the bank). Test load on top of the full bank and batches 1-3: 9,827 added, 50 held for review, 2 duplicates, 0 invalid. `build` now also drops symbol-only answers such as "@", which the importer rejects.

Batch 5 (episodes 2000-2004): 8,561 questions from the next 50,000 clues, deduped against the bank and batches 1-4
(14,306 facts were already in the bank). Test load on top of the full bank and batches 1-4: 8,520 added, 39 held for
review, 2 duplicates, 0 invalid.

Batch 6 (episodes 2004-2008): 7,900 questions from the next 50,000 clues, deduped against the bank and batches 1-5
(14,739 facts were already in the bank). Test load on top of the full bank and batches 1-5: 7,863 added, 36 held for
review, 1 duplicate, 0 invalid.

Batch 7 (episodes 2008-2012): 7,920 questions from the next 50,000 clues, deduped against the bank and batches 1-6
(15,882 facts were already in the bank). Test load on top of the full bank and batches 1-6: 7,883 added, 35 held for
review, 2 duplicates, 0 invalid.

Batch 8 (episodes 2012-2015): 8,059 questions from the next 50,000 clues, deduped against the bank and batches 1-7
(16,745 facts were already in the bank). Test load on top of the full bank and batches 1-7: 8,023 added, 34 held for
review, 2 duplicates, 0 invalid.

Batch 9 (episodes 2015-2019): 7,961 questions from the next 50,000 clues, deduped against the bank and batches 1-8
(17,109 facts were already in the bank). Test load on top of the full bank and batches 1-8: 7,914 added, 44 held for
review, 3 duplicates, 0 invalid.

Batch 10 (episodes 2019-2023): 8,539 questions from the next 50,000 clues, deduped against the bank and batches 1-9
(18,290 facts were already in the bank). Recent-news facts are kept only when the question pins them to a year. Test load
on top of the full bank and batches 1-9: 8,495 added, 41 held for review, 3 duplicates, 0 invalid.

Batch 11 (episodes 2023-2026, final batch): 7,612 questions from the last 44,110 clues, deduped against the bank and
batches 1-10 (16,934 facts were already in the bank). This completes the archive. Recent-news facts are kept only when
the question pins them to a year. Test load on top of the full bank and batches 1-10: 7,568 added, 41 held for review,
3 duplicates, 0 invalid.
