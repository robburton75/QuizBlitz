import type { Pool } from '../db/lib/db';

export function requirePreview(op: string, flags: { commit?: boolean; confirm?: boolean }) {
  if (op !== 'import' || flags.commit || flags.confirm)
    throw Error('Use --diagnose only for an import dry run without --commit or --confirm');
}

export const serverInfo = `
SELECT DB_NAME() AS DatabaseName, CONVERT(nvarchar(128), SERVERPROPERTY('Edition')) AS Edition,
       (SELECT create_date FROM sys.databases WHERE name = N'tempdb') AS TempDbCreated,
       SUM(CASE WHEN type = 0 THEN CONVERT(bigint, size) ELSE 0 END) / 128 AS DataFileMB,
       SUM(CASE WHEN type = 1 THEN CONVERT(bigint, size) ELSE 0 END) / 128 AS LogFileMB
FROM sys.database_files`;

// Report only counters for the procedure in this database. Never log SQL text.
const activity = `
SELECT r.session_id AS SessionId, r.status AS Status, r.wait_type AS WaitType,
       r.blocking_session_id AS Blocker, r.wait_time AS WaitMs,
       r.cpu_time AS CpuMs, r.logical_reads AS LogicalReads, r.writes AS Writes
FROM sys.dm_exec_requests AS r
CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) AS t
WHERE r.session_id <> @@SPID AND t.dbid = DB_ID()
  AND t.objectid = OBJECT_ID(N'ingest.usp_IngestFile')`;

export async function diagnosePreview<T>(pool: Pool, id: string, execute: () => Promise<T>): Promise<T> {
  const started = Date.now();
  const elapsed = () => Math.round((Date.now() - started) / 1000) + 's';
  let sampling: Promise<void> | undefined;
  const sample = async () => {
    try {
      const { recordset } = await pool.request().query(activity);
      console.log(id, elapsed(), recordset.length ? 'Visible SQL imports' : 'No visible SQL import session');
      if (recordset.length) console.table(recordset);
    } catch {
      clearInterval(timer);
      console.warn('SQL activity sampling unavailable. Continuing the dry run.');
    }
  };
  const timer = setInterval(() => {
    if (!sampling) sampling = sample().finally(() => { sampling = undefined; });
  }, 15_000);
  try {
    return await execute();
  } finally {
    clearInterval(timer);
    console.log(id, 'ingest.usp_IngestFile elapsed', elapsed());
    await sampling;
  }
}
