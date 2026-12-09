/**
 * Connection to the local SQL Server question database.
 *
 * Settings come from environment variables (or a `.env`-style file at database/db.env, which is git-ignored):
 *
 *   QUIZDB_SERVER     localhost (default), localhost\SQLEXPRESS, or host,port
 *   QUIZDB_DATABASE   QuizBlitz (default)
 *   QUIZDB_USER       SQL login (leave empty for Windows authentication)
 *   QUIZDB_PASSWORD
 *   QUIZDB_TRUSTED    true = Windows authentication (needs `npm install msnodesqlv8`, Windows only)
 *   QUIZDB_ODBC_DRIVER  ODBC driver for Windows authentication (default "ODBC Driver 17 for SQL Server")
 *   QUIZDB_ENCRYPT    true to require an encrypted connection (default false for a local server)
 */
import fs from 'node:fs';
import path from 'node:path';
import type * as Mssql from 'mssql';
import { PROJECT_ROOT } from '../../lib/content';

export type Sql = typeof Mssql;
export type Pool = Mssql.ConnectionPool;

export const SCHEMA_DIR = path.join(PROJECT_ROOT, 'database', 'schema');
const ENV_FILE = path.join(PROJECT_ROOT, 'database', 'db.env');

/** Loads database/db.env into process.env (existing variables win). */
export const loadEnvFile = () => {
  if (!fs.existsSync(ENV_FILE)) return;
  for (const raw of fs.readFileSync(ENV_FILE, 'utf8').split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith('#') || !line.includes('=')) continue;
    const i = line.indexOf('=');
    const key = line.slice(0, i).trim();
    const value = line.slice(i + 1).trim().replace(/^["']|["']$/g, '');
    if (process.env[key] === undefined) process.env[key] = value;
  }
};

export interface DbSettings {
  server: string;
  database: string;
  user?: string;
  password?: string;
  trusted: boolean;
  encrypt: boolean;
  odbcDriver: string;
}

export const readSettings = (overrides: Partial<DbSettings> = {}): DbSettings => {
  loadEnvFile();
  const env = process.env;
  const user = overrides.user ?? (env.QUIZDB_USER || undefined);
  return {
    server: overrides.server ?? env.QUIZDB_SERVER ?? 'localhost',
    database: overrides.database ?? env.QUIZDB_DATABASE ?? 'QuizBlitz',
    user,
    password: overrides.password ?? env.QUIZDB_PASSWORD,
    trusted: overrides.trusted ?? (env.QUIZDB_TRUSTED ? /^(1|true|yes)$/i.test(env.QUIZDB_TRUSTED) : !user),
    encrypt: overrides.encrypt ?? /^(1|true|yes)$/i.test(env.QUIZDB_ENCRYPT ?? ''),
    odbcDriver: overrides.odbcDriver ?? env.QUIZDB_ODBC_DRIVER ?? 'ODBC Driver 17 for SQL Server',
  };
};

/** "host\instance" and "host,port" are both accepted, as in SSMS. */
const splitServer = (server: string) => {
  const [hostPart, port] = server.split(',');
  const [host, instanceName] = hostPart.split('\\');
  return { host: host === '.' || host === '(local)' ? 'localhost' : host, instanceName, port: port ? Number(port) : undefined };
};

/** Opens a connection pool. `database` can be overridden, e.g. 'master' to create the database. */
export const connect = async (settings: DbSettings, database = settings.database): Promise<{ sql: Sql; pool: Pool }> => {
  const { host, instanceName, port } = splitServer(settings.server);

  if (settings.trusted) {
    let sql: Sql;
    try {
      sql = (await import('mssql/msnodesqlv8')).default as unknown as Sql;
    } catch {
      throw new Error(
        'Windows authentication needs the msnodesqlv8 driver: run `npm install msnodesqlv8`.\n' +
          'Or use a SQL login by setting QUIZDB_USER and QUIZDB_PASSWORD (see database/README.md).',
      );
    }
    const serverPart = `${host}${instanceName ? `\\${instanceName}` : ''}${port ? `,${port}` : ''}`;
    const pool = new sql.ConnectionPool({
      connectionString:
        `Driver={${settings.odbcDriver}};Server=${serverPart};Database=${database};Trusted_Connection=yes;` +
        `TrustServerCertificate=yes;`,
    } as unknown as Mssql.config);
    await pool.connect();
    return { sql, pool };
  }

  const sql = (await import('mssql')).default as unknown as Sql;
  const pool = new sql.ConnectionPool({
    server: host,
    port,
    database,
    user: settings.user,
    password: settings.password,
    requestTimeout: 300_000,
    options: { instanceName, encrypt: settings.encrypt, trustServerCertificate: true, enableArithAbort: true },
  });
  await pool.connect();
  return { sql, pool };
};

/** Splits a T-SQL script on GO lines, like sqlcmd and SSMS do. */
export const splitBatches = (script: string): string[] =>
  script
    .split(/^\s*GO\s*(?:--.*)?$/gim)
    .map((b) => b.trim())
    .filter((b) => b.length > 0);
