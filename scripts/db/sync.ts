/**
 * Records render results from a batch report in the database.
 *
 *   npm run db:sync -- out/batch/db-2026-12-14/batch-report.json
 *
 * rendered / skipped (already rendered)  -> Rendered, with the output path and video length
 * failed / invalid                       -> Failed (questions stay reserved; re-render, or cancel to free them)
 * Jobs whose name is not a video in the database are ignored.
 */
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { connect, readSettings } from './lib/db';

interface ReportJob {
  name: string;
  status: 'rendered' | 'skipped' | 'failed' | 'invalid' | 'pending';
  output?: string;
  videoSeconds?: number;
  error?: string;
}

const main = async () => {
  const { positionals, values } = parseArgs({ allowPositionals: true, options: { help: { type: 'boolean', default: false } } });
  if (values.help || positionals.length !== 1) {
    console.log('Usage: npm run db:sync -- <batch-report.json>');
    process.exit(values.help ? 0 : 1);
  }
  const reportPath = path.resolve(positionals[0]);
  const report = JSON.parse(fs.readFileSync(reportPath, 'utf8')) as { jobs: ReportJob[] };

  const { sql, pool } = await connect(readSettings());
  const counts: Record<string, number> = {};
  try {
    for (const job of report.jobs) {
      const status =
        job.status === 'rendered' || job.status === 'skipped' ? 'Rendered' : job.status === 'pending' ? null : 'Failed';
      if (!status) continue;
      const known = await pool
        .request()
        .input('name', sql.VarChar(100), job.name)
        .query<{ n: number }>('SELECT COUNT(*) AS n FROM video.Video WHERE OutputName = @name');
      if (known.recordset[0].n === 0) {
        counts.unknown = (counts.unknown ?? 0) + 1;
        continue;
      }
      await pool
        .request()
        .input('OutputName', sql.VarChar(100), job.name)
        .input('StatusCode', sql.VarChar(20), status)
        .input('OutputPath', sql.NVarChar(1000), job.output ?? null)
        .input('DurationSeconds', sql.Decimal(7, 2), job.videoSeconds ?? null)
        .input('Notes', sql.NVarChar(1000), job.error ? job.error.slice(0, 1000) : null)
        .execute('video.usp_SetVideoStatus');
      counts[status] = (counts[status] ?? 0) + 1;
    }
  } finally {
    await pool.close();
  }
  console.log(
    Object.entries(counts)
      .map(([k, v]) => `${k}: ${v}`)
      .join(', ') || 'Nothing to update.',
  );
};

main().catch((err) => {
  console.error(`Sync failed: ${(err as Error).message}`);
  process.exit(1);
});
