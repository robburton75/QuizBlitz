/**
 * Imports question files into the database.
 *
 *   npm run db:ingest -- questions/geography.txt
 *   npm run db:ingest -- questions/                    every .csv / .tsv / .txt / .json file in a folder
 *   npm run db:ingest -- questions/ --dry-run          check everything, change nothing
 *   npm run db:ingest -- file.txt --category Geography --difficulty Hard    defaults for rows that don't say
 *   npm run db:ingest -- file.txt --force              import again even though this exact file was imported
 *   npm run db:ingest -- file.csv --create-categories  add categories the database doesn't know yet
 *   npm run db:ingest -- questions/ --report out/ingest-report.json
 *
 * Each file is imported in one transaction by ingest.usp_IngestFile:
 *   - an unchanged file (same SHA-256) is skipped unless --force
 *   - invalid rows are skipped with the reason (bad option count, answer not among options, unknown category ...)
 *   - exact duplicates (same normalised question + answer, in the bank or earlier in the file) are skipped
 *   - near-duplicates are added but held for review (see content.vReviewQueue)
 * The exit code is 1 if any file failed to import or had invalid rows, so a scheduler can alert.
 */
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { connect, readSettings } from './lib/db';
import { decodeText, pickParser, tidyQuestions } from './lib/parsers';

const HELP = `Usage: npm run db:ingest -- <file|folder>... [--dry-run] [--force] [--format csv|txt|json]
                         [--category <name>] [--difficulty <name>] [--create-categories]
                         [--report <file.json>] [--quiet]`;

interface SummaryRow {
  BatchId: number | null;
  FileName: string;
  Status: string;
  RowsRead: number;
  RowsInserted: number;
  RowsForReview: number;
  RowsDuplicate: number;
  RowsInvalid: number;
  Message: string | null;
}

interface DetailRow {
  RowNumber: number;
  SourceLine: number | null;
  Outcome: string;
  QuestionText: string | null;
  QuestionId: number | null;
  MatchedQuestionId: number | null;
  MatchedQuestionText: string | null;
  MatchScore: number | null;
  Message: string | null;
}

const collectFiles = (inputs: string[], format?: string): string[] =>
  inputs.flatMap((input) => {
    const full = path.resolve(input);
    if (!fs.existsSync(full)) throw new Error(`Not found: ${input}`);
    if (fs.statSync(full).isDirectory()) {
      const ext = format ? [`.${format}`] : ['.csv', '.tsv', '.txt', '.json'];
      return fs
        .readdirSync(full)
        .filter((f) => ext.includes(path.extname(f).toLowerCase()))
        .sort()
        .map((f) => path.join(full, f));
    }
    return [full];
  });

const main = async () => {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      'dry-run': { type: 'boolean', default: false },
      force: { type: 'boolean', default: false },
      format: { type: 'string' },
      category: { type: 'string' },
      difficulty: { type: 'string' },
      'create-categories': { type: 'boolean', default: false },
      report: { type: 'string' },
      quiet: { type: 'boolean', default: false },
      help: { type: 'boolean', default: false },
    },
  });
  if (values.help || positionals.length === 0) {
    console.log(HELP);
    process.exit(values.help ? 0 : 1);
  }

  const files = collectFiles(positionals, values.format);
  if (files.length === 0) throw new Error('No question files found.');

  const settings = readSettings();
  const { sql, pool } = await connect(settings);
  const report: Array<{ file: string; summary?: SummaryRow; rows?: DetailRow[]; warnings?: string[]; error?: string }> = [];
  let problems = 0;

  try {
    for (const file of files) {
      const name = path.basename(file);
      const bytes = fs.readFileSync(file);
      const hash = crypto.createHash('sha256').update(bytes).digest();
      try {
        const { text, encoding } = decodeText(bytes);
        const parsed = pickParser(file, text, values.format)(text, name);
        if (encoding !== 'utf-8') parsed.warnings.push(`Read as ${encoding} (not UTF-8): check accented letters came through.`);
        const tidied = tidyQuestions(parsed.questions);
        if (tidied) parsed.warnings.push(`Reworded ${tidied} "Name the ...?" question(s) to "What/Which ...?"`);
        const result = await pool
          .request()
          .input('FileName', sql.NVarChar(260), name)
          .input('FilePath', sql.NVarChar(1000), file)
          .input('FileHash', sql.VarBinary(32), hash)
          .input('FileSizeBytes', sql.BigInt, bytes.length)
          .input('QuestionsJson', sql.NVarChar(sql.MAX), JSON.stringify(parsed.questions))
          .input('ParserName', sql.VarChar(50), parsed.parser)
          .input('ParserVersion', sql.VarChar(20), parsed.version)
          .input('DefaultCategory', sql.NVarChar(100), values.category ?? null)
          .input('DefaultDifficulty', sql.NVarChar(50), values.difficulty ?? null)
          .input('CreateCategories', sql.Bit, values['create-categories'])
          .input('Force', sql.Bit, values.force)
          .input('DryRun', sql.Bit, values['dry-run'])
          .output('BatchId', sql.Int)
          .execute('ingest.usp_IngestFile');

        const sets = result.recordsets as unknown as [SummaryRow[], DetailRow[]];
        const summary = sets[0][0];
        const rows = sets[1] ?? [];
        report.push({ file, summary, rows, warnings: parsed.warnings });
        if (summary.RowsInvalid > 0) problems++;

        const label = summary.Status === 'DryRun' ? 'DRY RUN' : summary.Status;
        console.log(
          `\n${name}: ${label}` +
            (summary.Status === 'AlreadyImported'
              ? `  (${summary.Message})`
              : `  read ${summary.RowsRead}, added ${summary.RowsInserted}, held for review ${summary.RowsForReview}, ` +
                `duplicates skipped ${summary.RowsDuplicate}, invalid ${summary.RowsInvalid}`),
        );
        for (const w of parsed.warnings) console.log(`  warning: ${w}`);
        if (!values.quiet) {
          for (const r of rows) {
            const where = r.SourceLine ? `line ${r.SourceLine}` : `row ${r.RowNumber}`;
            console.log(`  ${where.padEnd(10)} ${r.Outcome.padEnd(18)} ${(r.QuestionText ?? '').slice(0, 70)}`);
            if (r.Message) console.log(`  ${''.padEnd(10)} ${''.padEnd(18)} -> ${r.Message}`);
            if (r.MatchedQuestionText && r.Outcome !== 'DuplicateInFile')
              console.log(`  ${''.padEnd(10)} ${''.padEnd(18)}    "${r.MatchedQuestionText.slice(0, 70)}"`);
          }
        }
      } catch (err) {
        problems++;
        report.push({ file, error: (err as Error).message });
        console.error(`\n${name}: FAILED - ${(err as Error).message}`);
      }
    }
  } finally {
    await pool.close();
  }

  if (values.report) {
    fs.mkdirSync(path.dirname(path.resolve(values.report)), { recursive: true });
    fs.writeFileSync(values.report, JSON.stringify({ createdAt: new Date().toISOString(), dryRun: values['dry-run'], files: report }, null, 2));
    console.log(`\nReport: ${values.report}`);
  }
  const forReview = report.reduce((n, r) => n + (r.summary?.RowsForReview ?? 0), 0);
  if (forReview > 0 && !values['dry-run'])
    console.log(`\n${forReview} question(s) are waiting for review: SELECT * FROM content.vReviewQueue;`);
  process.exit(problems > 0 ? 1 : 0);
};

main().catch((err) => {
  console.error(`Ingest failed: ${(err as Error).message}`);
  process.exit(1);
});
