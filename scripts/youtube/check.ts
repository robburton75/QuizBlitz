// Local SQL Server smoke test. Never commits, drops a database or contacts YouTube.
import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { cautious, blockSeconds } from './throttle';
import { connect, readSettings, splitBatches } from '../db/lib/db';

async function check() {
  const settings = readSettings();
  console.log('Checking', settings.server, settings.database, settings.trusted ? 'Trusted' : 'SQL login');
  const { pool, sql } = await connect(settings);
  try {
    const tx = pool.transaction();
    await tx.begin();
    let rolled = false;
    tx.on('rollback', () => {
      rolled = true;
    });
    try {
      const query = (s: string) => tx.request().query(s);
      // Exercise the production SQL on private tables even when the schema is installed.
      const catalogue = readFileSync('scripts/youtube/catalogue.sql', 'utf8')
        .replaceAll('youtube.VideoSource', '@links')
        .replaceAll('youtube.Video', '@videos')
        .replaceAll('youtube.Source', '@sources')
        .replaceAll('WITH(UPDLOCK,HOLDLOCK)', '');
      const result = await query(`
        DECLARE @id int=1, @rows nvarchar(max)=N'[
          {"id":"7j3IMasRxJc","title":"7j3IMasRxJc"},
          {"id":"7J3IMasRxJc","title":"New title"}]';
        DECLARE @sources TABLE(Id int,LastScan datetime2);
        DECLARE @videos TABLE(VideoId varchar(11) COLLATE Latin1_General_100_BIN2 PRIMARY KEY,
          Title nvarchar(512),Seconds int);
        DECLARE @links TABLE(SourceId int,VideoId varchar(11) COLLATE Latin1_General_100_BIN2);
        INSERT @videos VALUES('7j3IMasRxJc',N'Original title',42);
        ${catalogue}
        SELECT Title FROM @videos ORDER BY VideoId;
      `);
      assert.deepEqual(
        result.recordset.map((row) => row.Title),
        ['New title', 'Original title'],
      );
      console.log('Catalogue registration and placeholder title check passed.');
      // Replay a blocked queue using private rows, even on an installed database.
      const throttle = readFileSync('scripts/youtube/throttle.sql', 'utf8')
        .replaceAll('youtube.Control', '@testControl')
        .replaceAll('youtube.RequestLog', '@testLog');
      const simulate = async (apply: boolean, longer: boolean) => {
        const result = await query(`
        DECLARE @testControl TABLE (Id int, GapSeconds int, HourCap int, DayCap int, BatchSize int,
          RestMinutes int, BatchCount int, PauseReason nvarchar(200), UntilUtc datetime2,
          LeaseEnd datetime2, RestUntil datetime2);
        DECLARE @testLog TABLE (Kind varchar(12), Started datetime2, Outcome varchar(30));
        DECLARE @started datetime2=DATEADD(minute,-5,SYSUTCDATETIME()),
          @apply bit=${apply ? 1 : 0}, @gapSeconds int=${cautious.GapSeconds}, @hourCap int=${cautious.HourCap},
          @dayCap int=${cautious.DayCap}, @batchSize int=${cautious.BatchSize},
          @restMinutes int=${cautious.RestMinutes}, @cooldown int=${blockSeconds};
        INSERT @testLog VALUES ('caption',@started,'Blocked');
        INSERT @testControl VALUES(1,30,40,150,20,15,18,'Blocked',DATEADD(second,${longer ? 120000 : 2},@started),NULL,NULL);
        ${throttle}
        SELECT GapSeconds, BatchCount, PauseReason, DATEDIFF(second,@started,UntilUtc) AS DelaySeconds,
          DATEDIFF(minute,@started,RestUntil) AS Rest FROM @testControl;
        `);
        const sets = Object.values(result.recordsets);
        assert.equal(sets[0][0].BatchCount, 0);
        const saved = sets[1][0];
        assert.equal(saved.GapSeconds, apply ? 180 : 30);
        assert.equal(saved.BatchCount, apply ? 0 : 18);
        assert.equal(saved.PauseReason, 'Blocked');
        assert.equal(saved.DelaySeconds, longer ? 120000 : apply ? 86402 : 2);
        assert.equal(saved.Rest, apply ? 30 : null);
      };
      await simulate(false, false);
      await simulate(true, false);
      await simulate(true, true);
      console.log('Throttle preview, rest, existing block and longer Retry-After checks passed.');
      // Existing SQL Server schemas should not have production queues locked for testing.
      const existing = await query("SELECT SCHEMA_ID('youtube') AS SchemaId, DB_NAME() AS DbName");
      assert.equal(existing.recordset[0].DbName.toLowerCase(), settings.database.toLowerCase());
      if (existing.recordset[0].SchemaId != null) {
        await query(readFileSync('scripts/youtube/report.sql', 'utf8'));
        await query('SELECT TOP 0 * FROM youtube.QuestionSource; SELECT TOP 0 * FROM youtube.Control');
        console.log('Schema already present. Views and control table readable. Queue tests skipped.');
      } else {
        const batches = splitBatches(readFileSync('database/youtube.sql', 'utf8'));
        for (let i = 0; i < 2; i++) for (const batch of batches) await tx.request().batch(batch);
        const claim = (sourceId = 0) =>
          tx
            .request()
            .input('sourceId', sql.Int, sourceId)
            .input('kind', sql.VarChar(12), 'caption')
            .input('url', sql.NVarChar(400), null)
            .input('token', sql.UniqueIdentifier, randomUUID())
            .query(readFileSync('scripts/youtube/claim.sql', 'utf8'))
            .then((r) => r.recordset[0]);
        assert.equal((await claim()).StopReason, 'No eligible episodes');
        await query("INSERT youtube.Video(VideoId) VALUES('7j3IMasRxJc'),('7J3IMasRxJc')");
        assert.equal((await claim(123)).StopReason, 'No eligible episodes');
        assert.equal((await claim()).Attempt, 1);
        assert.equal((await claim()).StopReason, 'Worker already running');
        await query(
          "UPDATE youtube.Control SET Lease=NULL,LeaseEnd=NULL; UPDATE youtube.Video SET Download='Downloaded' WHERE Download='Downloading'",
        );
        assert.ok((await claim()).WaitSeconds > 0);
        await query("UPDATE youtube.Control SET PauseReason='Manual'");
        assert.equal((await claim()).StopReason, 'Manual');
        await query(
          'UPDATE youtube.Control SET PauseReason=NULL,HourCap=1; UPDATE youtube.RequestLog SET Started=DATEADD(minute,-1,SYSUTCDATETIME())',
        );
        assert.ok((await claim()).WaitSeconds > 3400);
        await query('UPDATE youtube.Control SET HourCap=40,DayCap=1');
        assert.ok((await claim()).WaitSeconds > 86000);
        console.log('Schema replay, case-sensitive IDs, queue, lease, pause and rolling limits passed.');
      }
    } finally {
      if (!rolled) await tx.rollback();
    }
    console.log('SQL test rolled back. No installation performed.');
  } finally {
    await pool.close();
  }
}
check().catch((e) => {
  console.error(e.message);
  process.exitCode = 1;
});
