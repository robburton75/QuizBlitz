# QuizBlitz YouTube ingestion

After the dependency setup, run `npm run youtube:check` before installation. It tests the connection, replays the schema twice and exercises queue limits in a rolled-back transaction. It needs DDL permissions and may briefly take schema locks. With an installed schema it checks readability and tests catalogue and throttle SQL on private table variables. Keep other builds idle during the test.
Run from the repository root in PowerShell. No paid API, credentials for YouTube or media downloads. Use only permitted captions. Python handles public metadata and captions. SQL Server tracks the queue. Question extraction is a manual ChatGPT Plus handoff. This branch does not invoke a hosted model.

## First run

Use a separate checkout while another import is running. Install the usual QuizBlitz dependencies and the trusted driver. Use a private Python environment in the ignored out folder. Set QUIZ_PYTHON again in each new shell or leave it unset to use python on PATH.

~~~powershell
npm ci
npm install --no-save msnodesqlv8
python -m venv out/yt-env
$env:QUIZ_PYTHON = (Resolve-Path .\out\yt-env\Scripts\python.exe).Path
& $env:QUIZ_PYTHON -m pip install -r scripts/youtube/requirements.txt
npm run youtube:test
& $env:QUIZ_PYTHON scripts/youtube/test_provider.py
~~~

These tests use no database or live YouTube requests. For integration testing point the existing database/db.env at a separately built QuizBlitz test database first. See [database setup](../../database/README.md) for server and ODBC settings. Use QUIZDB_TRUSTED=true without user/password. Keep that file local. Confirm the target before setup. No changes to db:build. The additive migration creates the youtube schema and objects only, and requires an existing bank and SQL Server compatibility level 130 or higher.

~~~powershell
npm run youtube:setup
npm run youtube:setup
npm run youtube:video:add -- "https://youtu.be/7j3IMasRxJc"
npm run youtube:video:add -- "https://www.youtube.com/watch?v=7j3IMasRxJc"
npm run youtube:status
npm run youtube:download -- --limit 1
npm run youtube:export -- --batch-size 1
npm run youtube:status
~~~

On an empty queue expect one Pending video after both registrations, then Downloaded / AwaitingAnalysis if captions are available, then Analysing with an export UUID. Downloads take the oldest eligible queue entries globally. An unavailable episode stays visible. No audio fallback.

## Discovery

~~~powershell
npm run youtube:channel:add -- "https://www.youtube.com/@ChannelName"
npm run youtube:playlist:add -- "https://www.youtube.com/playlist?list=PLAYLIST_ID"
npm run youtube:channel:list
npm run youtube:preview -- 2 --limit 10
npm run youtube:scan -- 2 --start 1 --limit 50 --min 35 --max 60 --include "Chase" --exclude "clip,highlights"
npm run youtube:scan -- 2 --start 51 --limit 50
npm run youtube:download -- --limit 20
~~~

Replace 2 with a registered source ID. Omit it to scan all channel and playlist sources. Preview records an attempt only. Scans add matching videos to the database queue. Repeat filters on every page. The default window is the first 50 entries per source, maximum 150. Rescan the first page to pick up new uploads. Explicit windows may overlap when channels change. Video IDs are case-sensitive and globally unique. Rescanning preserves previous download and analysis states. Filters use comma-separated title fragments (any match) and minutes. Missing duration fails a duration filter. Known live/upcoming streams are skipped. Discovery depends on the metadata supplied by YouTube.

## Controls

~~~powershell
npm run youtube:pause
npm run youtube:status
npm run youtube:resume
npm run youtube:retry -- 7j3IMasRxJc
~~~

Pause lets the current operation finish. Resume clears the pause when allowed. Rerun download or scan to continue. Retry explicitly requeues a terminal failure, unavailable video or missing captions. Deferred episodes become eligible after 5 then 15 minutes. Run download again when due. Three consecutive operational failures, setup errors and detected blocks pause the queue. Investigate access restrictions before resuming. Caption HTTP Retry-After is honoured when supplied. Discovery tooling may hide underlying headers.

One active operation across processes, 120 second provider timeout, five minute recovery lease. Attempts including failures consume the rolling budget. Caption defaults are 30 seconds between starts, 40/hour, 150/24h and 15 minutes rest starting at every 20th reservation. Set stricter values in youtube.Control when idle. Discovery including previews has a separate 30 second interval, 10/hour and 30/day. These are application operations, not individual HTTP requests. A single operation may issue multiple requests. No guaranteed safe rate. Inspect youtube.RequestLog for history.

## Review and import

Upload out/youtube/<batch UUID>.txt and follow its prompt. Default five episodes per file. To recreate a file use npm run youtube:export -- --batch UUID. Find all batches with SELECT VideoId, ExportId, Analysis FROM youtube.Video. Treat generated answers as candidates. Review each URL and check the answer and wording before confirming. Keep uncertain items outside the import. Use the bank's existing categories and difficulties. Save one UTF-8 JSON array per episode in out/youtube. Example shape only, replace the placeholder reference with the actual evidence.

~~~json
[{"question":"What is the capital of Australia?","answer":"Canberra","category":"Geography","difficulty":"Easy","source":"https://example.org/replace-me","verified":true}]
~~~

~~~powershell
npm run youtube:import -- 7j3IMasRxJc out/youtube/7j3IMasRxJc.json
npm run youtube:import -- 7j3IMasRxJc out/youtube/7j3IMasRxJc.json --commit --confirm
npm run factcheck
~~~

First command uses the existing ingest dry run. Only the second commits. A source URL and flag are required but cannot establish factual accuracy. Check the existing factcheck configuration before running it, as it can operate across the bank. Imports use the standard duplicate and review rules. Analysed means the reviewed file was ingested, including any duplicates or review cases. It does not establish that every question passed fact checking. The episode TXT mirrors the reviewed input, including duplicates. Use youtube.QuestionSource for provenance and the existing bank for generation. Keep the generated files and transcripts private.

## Controlled channel runs

Use the source ID shown by `npm run youtube:channel:list`. This example uses channel 3. Run the scan once per group. A second scan can add another 20 clips.

~~~powershell
npm run youtube:status -- --report
npm run youtube:scan -- 3 --limit 50 --min 5 --max 15 --take 20
npm run youtube:download -- --source 3 --limit 20
npm run youtube:export -- --source 3 --batch-size 5
~~~

The scan checks up to 50 listings, filters for 5 to 15 minutes inclusive, skips known IDs across the catalogue and adds at most 20 distinct new IDs. Download works through the source's oldest eligible queue, including any earlier pending work. The limit counts attempts. Missing captions, retries and pauses can reduce the number of transcripts. All sources share the same throttle. To continue after an interruption, check status and resume downloads without rescanning.

Each export takes up to five ready transcripts from that source. Repeat the export command for subsequent groups. To recreate an existing file, use `npm run youtube:export -- --batch UUID`. Omit --source when recreating. A single export can contain up to 20 episodes.

## Import by export ID

Copy the export UUID from the TXT filename or the report. Ensure every outstanding video has a reviewed file at `youtube-imports/<VideoId>.json`, matching case exactly.

~~~powershell
$batch = '9138313e-5fb1-44f9-b5a9-f3ca16ce3913'
npm run youtube:import -- --batch $batch
~~~

Check the evidence and dry-run results before committing. The command checks every pending file before processing, skips completed videos, and ignores files outside the selected batch. Each episode commits separately. After a failure, fix the problem and rerun the same batch. Duplicates between files can change totals between preview and commit.

~~~powershell
npm run youtube:import -- --batch $batch --commit --confirm
npm run youtube:status -- --report
npm run factcheck -- --youtube-batch $batch --only unchecked --dry-run --report "out/youtube/check-$batch.csv"
~~~

The report counts each video once per linked source. InsertedPerMinute uses imported clips with known positive durations and excludes duplicates and rows held for review. Export totals count each video once across sources. The fact checker only considers active or pending-review questions created by the specified export's imports. If the export has no eligible questions, zero questions are checked. A dry run can contact reference services and write the CSV. Remove --dry-run to record the checks in SQL Server. Review unresolved results before using the questions.

## If a SQL import times out

YouTube imports allow up to five minutes per SQL request, including previews.
This also applies to Windows trusted connections. Caption limits are unchanged.
A timeout can leave earlier episodes in the same batch committed. Check
`npm run youtube:status -- --report` and preview the same batch again.
Completed episodes are skipped. If the timeout persists, record the episode
ID and failing step and check SQL Server for blocking or slow queries before
retrying. No new caption download is needed.

If the status report also fails to connect, check the SQL service and instance
before retrying. For local Windows installations, run
`Get-Service -Name 'MSSQLSERVER','MSSQL$*' -ErrorAction SilentlyContinue`.
Wait until the status report works. Run one preview with diagnostics using
the original export ID, for example

~~~powershell
npm run youtube:import -- --batch 758b3223-9c43-46e2-b2b5-843a5418b3da --diagnose
~~~

This uses the existing dry run and refuses both commit flags. It reports SQL
edition, database file allocation and elapsed time per procedure call.
Every 15 seconds it checks for visible ingest requests in this database.
Run imports one at a time so other sessions do not confuse the result.
A positive blocker ID identifies a blocking session at that instant.
A missing sample can mean restricted visibility. No extra permissions are
required to continue the preview. An unavailable monitor stops sampling
without cancelling or retrying the import. No SQL text or credentials are
printed by the monitor. A successful preview still needs a separate commit.

History sampling is independent of the YouTube queue. If PowerShell skipped
the sample after an import failure, run this command on its own after the
preceding History review has been applied. Keep the original sample files.

~~~powershell
npm exec --offline -- tsx scripts/factcheck/category-preview.ts --category HISTORY --next
~~~

## If YouTube returns HTTP 429

Leave the queue paused. Run `npm run youtube:status` to see PauseReason and UntilUtc without contacting YouTube. The caption job returns to Pending and the request still counts against the rolling limits. The worker saves no partial transcript for that attempt. Completed captions can still be exported and reviewed. A block stops scans as well as caption downloads.

An UntilUtc value is the earliest time the app permits a manual resume. It does not guarantee access. Older versions stored the time of the block when no usable Retry-After header was available. In that case, a conservative first step is to wait at least 24 hours from the block. Respect longer waits. If access is permitted again, use `npm run youtube:resume` and try one queued item with `npm run youtube:download -- --source 3 --limit 1` for source 3. If blocked again, stop. Avoid repeated retries. No new scan or explicit retry is needed. Avoid sharing signed caption URLs. Earlier raw request details may still exist in the local SQL log.

## Optional cautious caption limits

For an existing installation, run the check and preview first. These commands never contact YouTube.

~~~powershell
npm run youtube:check
npm run youtube:setup -- --throttle cautious
~~~

To apply the preview, run the following from the same checkout when no request is running.

~~~powershell
npm run youtube:setup -- --throttle cautious --confirm
npm run youtube:status
~~~

This form of setup changes only the existing youtube.Control row. It keeps stricter settings, all request history, and any pause. It leaves the current video queue alone. There is no new database schema or installation step.

- Allow at least 180 seconds between caption attempts, at most 10 per rolling hour and 40 per rolling 24 hours.
- Rest for at least 30 minutes from the start of every fifth caption attempt. If the existing batch counter already meets the new threshold, the batch closes and any remaining rest runs from the last caption attempt. The rolling totals stay intact.
- With all five settings at these values or stricter, any new Blocked result, including HTTP 429, pauses all YouTube work for at least 24 hours. A longer Retry-After takes precedence. Applying the profile during a block also sets a minimum wait based on the most recent logged block. Running the preview again does not restart the clock.
- The pause stays in place until you explicitly resume it. Check UntilUtc and any restrictions before considering a single permitted test. The limits reduce request frequency and cannot guarantee access. Discovery limits and the number of transcripts per export are unchanged.
