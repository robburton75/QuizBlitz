/**
 * End-to-end test of the question database against a real SQL Server.
 * Creates a scratch database (default QuizBlitz_Test), DROPS it first if it exists, and runs the CLIs and
 * procedures through import, duplicate detection, review, planning, cooldowns, export and render sync.
 *
 *   npm run db:test
 *   npm run db:test -- --database MyScratchDb --keep      keep the database afterwards for a look around
 */
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { validateQuiz } from '../../src/utils/validation';
import { PROJECT_ROOT } from '../lib/content';
import { connect, readSettings } from './lib/db';

const { values } = parseArgs({
  options: { database: { type: 'string', default: 'QuizBlitz_Test' }, keep: { type: 'boolean', default: false } },
});
const DB = values.database;
if (!/_test$|test/i.test(DB)) throw new Error('Refusing to run: the test database name must contain "test" (it is dropped).');

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'quizdb-test-'));
const env = { ...process.env, QUIZDB_DATABASE: DB };
const tsx = path.join(PROJECT_ROOT, 'node_modules', '.bin', process.platform === 'win32' ? 'tsx.cmd' : 'tsx');

const cli = (script: string, args: string[]) => {
  const r = spawnSync(tsx, [path.join(PROJECT_ROOT, 'scripts', 'db', script), ...args], {
    env,
    encoding: 'utf8',
    shell: process.platform === 'win32',
  });
  return { code: r.status, out: `${r.stdout}${r.stderr}` };
};

let passed = 0;
const step = async (name: string, fn: () => Promise<void> | void) => {
  try {
    await fn();
    passed++;
    console.log(`  ok   ${name}`);
  } catch (err) {
    console.error(`  FAIL ${name}\n${(err as Error).stack}`);
    process.exit(1);
  }
};

const q = (question: string, options: string[], correctAnswer: string, extra: Record<string, string> = {}) => ({
  question,
  options,
  correctAnswer,
  explanation: extra.explanation ?? `Because ${correctAnswer}.`,
  ...extra,
});

const writeJson = (name: string, data: unknown) => {
  const file = path.join(tmp, name);
  fs.writeFileSync(file, JSON.stringify(data, null, 2));
  return file;
};

const main = async () => {
  const settings = readSettings({ database: DB });
  const master = await connect(settings, 'master');
  await master.pool.request().batch(
    `IF DB_ID(N'${DB}') IS NOT NULL BEGIN ALTER DATABASE [${DB}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [${DB}]; END`,
  );
  await master.pool.close();

  console.log(`Testing against ${DB} on ${settings.server}`);

  await step('build creates the database', () => {
    const r = cli('build.ts', []);
    assert.equal(r.code, 0, r.out);
  });
  await step('build is idempotent (second run)', () => {
    const r = cli('build.ts', []);
    assert.equal(r.code, 0, r.out);
  });

  const { pool } = await connect(settings);
  const one = async <T>(query: string): Promise<T> => (await pool.request().query<T>(query)).recordset[0];
  const all = async <T>(query: string): Promise<T[]> => (await pool.request().query<T>(query)).recordset;

  try {
    await step('normalisation', async () => {
      const r = await one<{ a: string; b: string; c: string }>(
        `SELECT a = content.fn_NormaliseText(N'  What''s the  capital of Côte d’Ivoire?! '),
                b = content.fn_NormaliseAnswer(N'The Nile'),
                c = (SELECT STRING_AGG(Token, ',') WITHIN GROUP (ORDER BY Token) FROM content.fn_Tokens(N'how many hearts does an octopus have'))`,
      );
      assert.equal(r.a, 'what s the capital of cote d ivoire');
      assert.equal(r.b, 'nile');
      assert.equal(r.c, 'heart,octopus');
    });

    const bank = path.join(PROJECT_ROOT, 'batch', 'question-bank.json');
    await step('import the 60-question sample bank', () => {
      const r = cli('ingest.ts', [bank, '--difficulty', 'Medium']);
      assert.equal(r.code, 0, r.out);
    });
    await step('every sample question is in the bank', async () => {
      const r = await one<{ n: number }>(`SELECT COUNT(*) AS n FROM content.Question`);
      assert.equal(r.n, 60);
    });
    await step('the same file again is skipped', () => {
      const r = cli('ingest.ts', [bank, '--difficulty', 'Medium']);
      assert.equal(r.code, 0, r.out);
      assert.match(r.out, /AlreadyImported/);
    });

    const tricky = writeJson('tricky.json', [
      // 1 exact duplicate of a bank question, with different case/punctuation/spacing and a leading article
      { category: 'Geography', difficulty: 'Hard', ...q('what is the CAPITAL city of canada', ['Toronto', 'Ottawa', 'Vancouver'], 'Ottawa') },
      // 2 brand new
      { category: 'Science', difficulty: 'Easy', ...q('What is the chemical symbol for gold?', ['Au', 'Ag', 'Gd'], 'Au', { funFact: 'From the Latin aurum.' }) },
      // 3 same as row 2 (in-file duplicate)
      { category: 'Science', difficulty: 'Easy', ...q('What is the chemical symbol for Gold', ['Ag', 'Au', 'Gd'], 'Au') },
      // 4 reworded version of row 2, same answer -> held for review
      { category: 'Science', difficulty: 'Easy', ...q('Gold is represented by which chemical symbol?', ['Au', 'Go', 'Gl'], 'Au') },
      // 5 same wording as row 2 but a different answer -> held for review
      { category: 'Science', difficulty: 'Easy', ...q('What is the chemical symbol for gold?', ['Au', 'Ag', 'Gd'], 'Ag') },
      // 6-10 invalid
      { category: 'Science', difficulty: 'Easy', ...q('Which planet is red?', ['Mars', 'Venus'], 'Jupiter') },
      { category: 'Science', difficulty: 'Easy', ...q('Five options?', ['A', 'B', 'C', 'D', 'E'], 'A') },
      { category: 'Cooking', difficulty: 'Easy', ...q('Unknown category?', ['A', 'B', 'C'], 'A') },
      { category: 'Science', difficulty: 'Easy', question: 'No answer?', options: ['A', 'B', 'C'] },
      { category: 'Science', difficulty: 'Easy', ...q('Two options the same?', ['Mars', 'mars', 'Venus'], 'Venus') },
      // 11 new, distinct
      { category: 'Sports', difficulty: 'Medium', ...q('How many pins are used in ten-pin bowling?', ['9', '10', '12'], '10') },
      // 12 same as row 2 apart from filler words -> duplicate
      { category: 'Science', difficulty: 'Easy', ...q('Gold has which chemical symbol?', ['Au', 'Go', 'Gl'], 'Au') },
    ]);

    await step('dry run reports but changes nothing', async () => {
      const before = await one<{ n: number }>(`SELECT COUNT(*) AS n FROM ingest.StagingQuestion`);
      const r = cli('ingest.ts', [tricky, '--dry-run']);
      assert.match(r.out, /DRY RUN/);
      const after = await one<{ n: number }>(`SELECT COUNT(*) AS n FROM ingest.StagingQuestion`);
      assert.equal(after.n, before.n);
    });

    await step('duplicates, near-duplicates and invalid rows are classified', async () => {
      const r = cli('ingest.ts', [tricky]);
      assert.equal(r.code, 1, 'invalid rows should give exit code 1');
      const rows = await all<{ RowNumber: number; Outcome: string; Message: string | null }>(
        `SELECT sq.RowNumber, o.Code AS Outcome, sq.Message
         FROM ingest.StagingQuestion AS sq JOIN ref.IngestOutcome AS o ON o.IngestOutcomeId = sq.IngestOutcomeId
         WHERE sq.BatchId = (SELECT MAX(BatchId) FROM ingest.Batch) ORDER BY sq.RowNumber`,
      );
      const outcome = Object.fromEntries(rows.map((x) => [x.RowNumber, x.Outcome]));
      assert.deepEqual(outcome, {
        1: 'ExactDuplicate',
        2: 'Inserted',
        3: 'DuplicateInFile',
        4: 'InsertedForReview',
        5: 'InsertedForReview',
        6: 'Invalid',
        7: 'Invalid',
        8: 'Invalid',
        9: 'Invalid',
        10: 'Invalid',
        11: 'Inserted',
        12: 'DuplicateInFile',
      }, JSON.stringify(rows, null, 1));
      const msg = Object.fromEntries(rows.map((x) => [x.RowNumber, x.Message ?? '']));
      assert.match(msg[6], /not one of the options/);
      assert.match(msg[7], /5 options/);
      assert.match(msg[8], /unknown category "Cooking"/);
      assert.match(msg[9], /correct answer is missing/);
      assert.match(msg[10], /two options are the same/);
    });

    await step('category alias "Sports" resolved to Sport', async () => {
      const r = await one<{ c: string }>(
        `SELECT c = c.Name FROM content.Question AS q JOIN ref.Category AS c ON c.CategoryId = q.CategoryId
         WHERE q.QuestionText LIKE N'How many pins%'`,
      );
      assert.equal(r.c, 'Sport');
    });

    await step('answers are stored once and shared', async () => {
      const r = await one<{ n: number }>(`SELECT COUNT(*) AS n FROM content.Answer WHERE AnswerText = N'Au'`);
      assert.equal(r.n, 1);
    });

    await step('review queue and decisions', async () => {
      const queue = await all<{ QuestionId: number; SimilarQuestionId: number; MatchReason: string }>(
        `SELECT QuestionId, SimilarQuestionId, MatchReason FROM content.vReviewQueue ORDER BY QuestionId`,
      );
      assert.ok(queue.length >= 2, JSON.stringify(queue));
      const reworded = queue.find((x) => x.MatchReason === 'SimilarWordingSameAnswer');
      const conflict = queue.find((x) => x.MatchReason === 'SameQuestionDifferentAnswer');
      assert.ok(reworded && conflict, JSON.stringify(queue));

      await pool.request().query(`EXEC content.usp_ResolveSimilarity ${reworded.QuestionId}, ${reworded.SimilarQuestionId}, 'Related'`);
      await pool.request().query(`EXEC content.usp_ResolveSimilarity ${conflict.QuestionId}, ${conflict.SimilarQuestionId}, 'Duplicate'`);
      const s = await all<{ QuestionId: number; Status: string }>(
        `SELECT QuestionId, Status FROM content.vQuestionDetail WHERE QuestionId IN (${reworded.QuestionId}, ${conflict.QuestionId})`,
      );
      const status = Object.fromEntries(s.map((x) => [x.QuestionId, x.Status]));
      // the reworded question may have other open reviews; resolve any that remain as Distinct
      for (const rest of await all<{ QuestionId: number; SimilarQuestionId: number }>(`SELECT QuestionId, SimilarQuestionId FROM content.vReviewQueue`))
        await pool.request().query(`EXEC content.usp_ResolveSimilarity ${rest.QuestionId}, ${rest.SimilarQuestionId}, 'Distinct'`);
      assert.equal(status[conflict.QuestionId], 'Rejected');
      const after = await one<{ Status: string }>(`SELECT Status FROM content.vQuestionDetail WHERE QuestionId = ${reworded.QuestionId}`);
      assert.equal(after.Status, 'Active');
    });

    await step('a rejected question is recognised if imported again', async () => {
      const file = writeJson('again.json', [
        { category: 'Science', difficulty: 'Easy', ...q('What is the chemical symbol for gold?', ['Au', 'Ag', 'Gd'], 'Ag') },
      ]);
      const r = cli('ingest.ts', [file]);
      assert.match(r.out, /previously rejected/, r.out);
    });

    /* ---- CSV files in the layouts seen so far, and variations ---- */
    const csv = (name: string, text: string) => {
      const file = path.join(tmp, name);
      fs.writeFileSync(file, text);
      return file;
    };
    await step('CSV: answer-only rows, numeric difficulty, sub-category, ids', async () => {
      const file = csv('myth_elite.csv', [
        'id,question,answer,category,sub_category,difficulty,question_type',
        '1,Who is the god of the sea?,Poseidon,Mythology,Greek Mythology - Roles,1,direct',
        '2,Who is the god of the sea in Roman mythology?,Neptune,Mythology,Roman Mythology - Roles,1,direct',
        '3,Which Greek figure is the god of the sea?,Poseidon,Mythology,Greek Mythology - Roles,1,direct',
        '4,Who is the god of wine in Greek mythology?,Dionysus,Mythology,Greek Mythology - Roles,1,direct',
        '5,Who is the goddess of wisdom in Greek mythology?,Athena,Mythology,Greek Mythology - Roles,1,direct',
        '6,What weapon does Zeus wield in Greek mythology?,Thunderbolt,Mythology,Greek Mythology - Symbols,4,direct',
        '7,Who is the god of war in Roman mythology?,Mars,Mythology,Roman Mythology - Roles,2,direct',
        '8,Who is the god of love in Roman mythology?,Cupid,Mythology,Roman Mythology - Roles,1,direct',
        '',
      ].join('\r\n'));
      const r = cli('ingest.ts', [file]);
      assert.equal(r.code, 0, r.out);
      assert.match(r.out, /added 7, held for review 0, duplicates skipped 1/, r.out);
      const q = await one<{ SubCategory: string; Difficulty: string; SourceRef: string; Options: string; Explanation: string | null }>(
        `SELECT SubCategory, Difficulty, SourceRef, Options, Explanation FROM content.vQuestionDetail WHERE QuestionText = N'What weapon does Zeus wield in Greek mythology?'`,
      );
      assert.deepEqual({ ...q }, { SubCategory: 'Greek Mythology - Symbols', Difficulty: 'Expert', SourceRef: '6', Options: 'Thunderbolt', Explanation: null });
    });
    await step('CSV: a later file adds the trap flag and clearer wording to existing questions', async () => {
      const file = csv('myth_trap.csv', [
        'id,question,answer,category,sub_category,difficulty,question_type,is_trap',
        '1,Which Greek figure is the god of the sea? (Greek mythology),Poseidon,Mythology,Greek Mythology - Roles,1,direct,True',
        '2,Who is the god of the sea in Greek mythology?,Poseidon,Mythology,Greek Mythology - Roles,1,direct,True',
        '3,Who is the god of wine in Greek mythology?,Dionysus,Mythology,Greek Mythology - Roles,1,direct,False',
      ].join('\n'));
      const r = cli('ingest.ts', [file]);
      assert.equal(r.code, 0, r.out);
      assert.match(r.out, /added 0, held for review 0, duplicates skipped 3/, r.out);
      const q = await all<{ QuestionText: string; IsTrap: boolean }>(
        `SELECT QuestionText, IsTrap FROM content.Question WHERE QuestionText LIKE N'%god of the sea%' OR QuestionText LIKE N'%god of wine in Greek%' ORDER BY QuestionId`,
      );
      assert.deepEqual(q.map((x) => [x.QuestionText, x.IsTrap]), [
        ['Who is the god of the sea in Greek mythology?', true],
        ['Who is the god of the sea in Roman mythology?', null],
        ['Who is the god of wine in Greek mythology?', false],
      ]);
    });
    await step('CSV variations: semicolons, quotes, option columns, letter answers, wrong-answer columns', async () => {
      const file = csv('variants.txt', [
        'Question;Option A;Option B;Option C;Correct;Topic;Level;Notes',
        '"Which planet is nicknamed the ""Morning Star""?";Mars;Venus;Jupiter;B;Science;Easy;ignored',
        '"What do bees make, mostly?";Honey;Silk;Wax;Honey;Science;2;',
      ].join('\n'));
      const r = cli('ingest.ts', [file]);
      assert.equal(r.code, 0, r.out);
      assert.match(r.out, /Ignored column\(s\): Notes/);
      const q = await one<{ CorrectAnswer: string; Options: string }>(
        `SELECT CorrectAnswer, Options FROM content.vQuestionDetail WHERE QuestionText = N'Which planet is nicknamed the "Morning Star"?'`,
      );
      assert.deepEqual({ ...q }, { CorrectAnswer: 'Venus', Options: 'Mars | Venus | Jupiter' });

      const file2 = csv('wrong-cols.csv', 'question,answer,wrong1,wrong2,category,difficulty\nWhat is the largest planet?,Jupiter,Saturn,Neptune,Science,Easy\n');
      const r2 = cli('ingest.ts', [file2]);
      assert.equal(r2.code, 0, r2.out);
      const q2 = await one<{ Options: string }>(`SELECT Options FROM content.vQuestionDetail WHERE QuestionText = N'What is the largest planet?'`);
      assert.equal(q2.Options, 'Jupiter | Saturn | Neptune');
    });
    await step('a .txt that is not a table is refused with a clear message', () => {
      const r = cli('ingest.ts', [csv('free.txt', 'Q1. What is 2+2?\nA) 3\nB) 4\n')]);
      assert.equal(r.code, 1);
      assert.match(r.out, /not a table with a header row/);
    });

    /* ---- planning and cooldowns ---- */
    const outDir = path.join(tmp, 'export');
    await step('export plans a week of videos and writes renderer-valid JSON + manifest', () => {
      const r = cli('export.ts', ['--start', '2027-01-04', '--days', '7', '--per-day', '1', '--questions', '3',
        '--categories', 'GEOGRAPHY,HISTORY,SCIENCE,SPORT,GENERAL_KNOWLEDGE', '--out', outDir]);
      assert.equal(r.code, 0, r.out);
      const manifest = JSON.parse(fs.readFileSync(path.join(outDir, 'manifest.json'), 'utf8'));
      assert.equal(manifest.jobs.length, 7);
      for (const job of manifest.jobs) {
        const quiz = validateQuiz(JSON.parse(fs.readFileSync(path.join(outDir, job.quiz), 'utf8')), job.quiz);
        assert.equal(quiz.questions.length, 3);
        assert.ok(!/\{(category|count|categoryLower)\}/.test(JSON.stringify(quiz)), 'placeholders filled');
        assert.ok(fs.existsSync(path.join(outDir, job.theme)), `theme file ${job.theme}`);
      }
    });

    await step('answer-only questions get believable wrong answers from the same topic', async () => {
      const r = await pool.request().query(
        `DECLARE @id int; EXEC video.usp_PlanVideo @CategoryCode = 'MYTHOLOGY', @QuestionCount = 3, @ScheduledFor = '2027-03-01', @Silent = 1, @VideoId = @id OUTPUT;
         SELECT vq.Position, a.AnswerText, IsCorrect = CASE WHEN qa.AnswerId = a.AnswerId THEN 1 ELSE 0 END
         FROM video.VideoQuestion vq JOIN video.VideoQuestionOption o ON o.VideoId = vq.VideoId AND o.Position = vq.Position
         JOIN content.Answer a ON a.AnswerId = o.AnswerId JOIN content.vQuestionAnswer qa ON qa.QuestionId = vq.QuestionId
         WHERE vq.VideoId = @id`,
      );
      const rows = r.recordset as Array<{ Position: number; AnswerText: string; IsCorrect: number }>;
      for (const p of [1, 2, 3]) {
        const opts = rows.filter((x) => x.Position === p);
        assert.equal(opts.length, 3, JSON.stringify(rows));
        assert.equal(opts.filter((x) => x.IsCorrect).length, 1);
        assert.equal(new Set(opts.map((x) => x.AnswerText)).size, 3);
      }
      const json = (await pool.request().query(`DECLARE @v int = (SELECT MAX(VideoId) FROM video.Video); EXEC video.usp_GetVideoJson @VideoId = @v`)).recordset[0].QuizJson;
      const quiz = validateQuiz(JSON.parse(json), 'mythology');
      assert.ok(quiz.questions.every((x) => x.explanation === undefined), 'no explanation key when there is none');
      await pool.request().query(`DECLARE @n varchar(100) = (SELECT OutputName FROM video.Video WHERE VideoId = (SELECT MAX(VideoId) FROM video.Video));
                                  EXEC video.usp_SetVideoStatus @OutputName = @n, @StatusCode = 'Cancelled'`);
    });

    await step('no question is used twice within its cooldown', async () => {
      const clashes = await all<{ QuestionId: number }>(
        `SELECT vq1.QuestionId
         FROM video.VideoQuestion AS vq1 JOIN video.vVideoUsage AS u1 ON u1.VideoId = vq1.VideoId
         JOIN video.VideoQuestion AS vq2 ON vq2.QuestionId = vq1.QuestionId AND vq2.VideoId > vq1.VideoId
         JOIN video.vVideoUsage AS u2 ON u2.VideoId = vq2.VideoId
         WHERE ABS(DATEDIFF(day, u1.UsageDate, u2.UsageDate)) < 90`,
      );
      assert.equal(clashes.length, 0);
    });

    await step('no correct answer repeats inside a video', async () => {
      const r = await all<{ VideoId: number }>(
        `SELECT vq.VideoId FROM video.VideoQuestion AS vq JOIN content.vQuestionAnswer AS qa ON qa.QuestionId = vq.QuestionId
         GROUP BY vq.VideoId, qa.NormalisedAnswer HAVING COUNT(*) > 1`,
      );
      assert.equal(r.length, 0);
    });

    await step('running out of questions gives a clear error', async () => {
      // Geography has 12 sample questions; ask for 20 in one video
      await assert.rejects(
        pool.request().query(`EXEC video.usp_PlanVideo @CategoryCode = 'GEOGRAPHY', @QuestionCount = 20, @ScheduledFor = '2027-01-05'`),
        /Not enough questions for a 20-question Geography video/,
      );
    });

    await step('cooldown blocks reuse until it expires, and cancelling frees questions', async () => {
      const avail = async (d: string) =>
        (await one<{ n: number }>(`SELECT COUNT(*) AS n FROM content.fn_AvailableQuestions('${d}', (SELECT CategoryId FROM ref.Category WHERE Code = 'GEOGRAPHY'))`)).n;
      const total = (await one<{ n: number }>(`SELECT COUNT(*) AS n FROM content.Question q JOIN ref.Category c ON c.CategoryId = q.CategoryId AND c.Code = 'GEOGRAPHY' WHERE q.QuestionStatusId = 1`)).n;
      const nearby = await avail('2027-01-10');
      assert.ok(nearby < total, `some geography questions should be in cooldown (${nearby} of ${total})`);
      assert.equal(await avail('2027-12-31'), total, 'all available again a year later');

      const geo = await all<{ OutputName: string }>(
        `SELECT OutputName FROM video.Video v JOIN ref.Category c ON c.CategoryId = v.CategoryId WHERE c.Code = 'GEOGRAPHY'`,
      );
      for (const v of geo) await pool.request().query(`EXEC video.usp_SetVideoStatus @OutputName = '${v.OutputName}', @StatusCode = 'Cancelled'`);
      assert.equal(await avail('2027-01-10'), total, 'cancelled videos free their questions');
      for (const v of geo) await pool.request().query(`EXEC video.usp_SetVideoStatus @OutputName = '${v.OutputName}', @StatusCode = 'Planned'`);
      assert.equal(await avail('2027-01-10'), nearby);
    });

    await step('render report sync and publication', async () => {
      const names = (await all<{ OutputName: string }>(`SELECT TOP 2 OutputName FROM video.Video ORDER BY VideoId`)).map((x) => x.OutputName);
      const report = writeJson('batch-report.json', {
        jobs: [
          { name: names[0], status: 'rendered', output: `out/${names[0]}.mp4`, videoSeconds: 42.4 },
          { name: names[1], status: 'failed', error: 'boom' },
          { name: 'not-a-db-video', status: 'rendered' },
        ],
      });
      const r = cli('sync.ts', [report]);
      assert.equal(r.code, 0, r.out);
      assert.match(r.out, /Rendered: 1, Failed: 1, unknown: 1/);
      await pool.request().query(`EXEC video.usp_RecordPublication @OutputName = '${names[0]}', @PlatformCode = 'TIKTOK', @PostUrl = N'https://example.com/1'`);
      const s = await one<{ Status: string; Platforms: string }>(`SELECT Status, Platforms FROM video.vVideoSummary WHERE OutputName = '${names[0]}'`);
      assert.deepEqual({ ...s }, { Status: 'Published', Platforms: 'TikTok' });
    });

    await step('usage and stock views', async () => {
      const used = await one<{ n: number }>(`SELECT COUNT(*) AS n FROM content.vQuestionUsage WHERE TimesUsed > 0`);
      assert.equal(used.n, 21); // 7 videos x 3 questions (the cancelled mythology video does not count)
      const stock = await all(`SELECT * FROM content.vQuestionStock`);
      assert.ok(stock.length > 0);
    });

    await step('a re-export reproduces the same JSON', async () => {
      const name = (await one<{ OutputName: string }>(`SELECT TOP 1 OutputName FROM video.Video WHERE ScheduledFor < '2027-02-01' ORDER BY VideoId DESC`)).OutputName;
      const first = fs.readFileSync(path.join(outDir, 'quizzes', `${name}.json`), 'utf8');
      const again = path.join(tmp, 'again');
      const r = cli('export.ts', ['--videos', name, '--out', again]);
      assert.equal(r.code, 0, r.out);
      assert.equal(fs.readFileSync(path.join(again, 'quizzes', `${name}.json`), 'utf8'), first);
    });

  } finally {
    await pool.close();
  }

  if (!values.keep) {
    const m = await connect(settings, 'master');
    await m.pool.request().batch(`ALTER DATABASE [${DB}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [${DB}];`);
    await m.pool.close();
  }
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`\n${passed} checks passed.`);
};

main().catch((err) => {
  console.error((err as Error).stack);
  process.exit(1);
});
