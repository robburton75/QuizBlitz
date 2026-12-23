import assert from 'node:assert/strict';
import sql from 'mssql';
import { readFileSync } from 'node:fs';
import { importRequest, source, select, review, outcome, batchId, pendingFiles, takeNew } from './core';
import { requirePreview } from './import-diagnostics';
import { blockDelay, tighten } from './throttle';
import { parseJson } from '../db/lib/parsers';
import { splitBatches } from '../db/lib/db';
const id = '7j3IMasRxJc',
  root = 'https://www.youtube.com';
assert.equal(source('video', 'https://youtu.be/' + id + '?si=xyz'), id);
assert.equal(source('video', root + '/watch?v=' + id + '&list=PL123'), id);
assert.equal(source('playlist', root + '/watch?v=' + id + '&list=PL123'), root + '/playlist?list=PL123');
assert.equal(source('channel', root + '/@Example'), root + '/@Example/videos');
for (const url of ['https://youtube.com.invalid/@fake', 'https://evil@youtube.com/@fake', root + '/redirect'])
  assert.throws(() => source('channel', url));
const item = { id, title: 'The Chase UK', seconds: 2640 };
assert.deepEqual(
  select(
    [item, { ...item, seconds: 10 }, { ...item, title: 'Chase highlights' }, { ...item, live: 'is_live' }],
    'chase',
    'highlights',
    35,
    60,
  ),
  [item],
);
assert.equal(outcome('Deferred', 2), 'Deferred');
assert.equal(outcome('Deferred', 3), 'Failed');
assert.equal(outcome('Blocked', 3), 'Blocked');
const q = {
  question: 'Capital of Australia?',
  answer: 'Canberra',
  category: 'Geography',
  difficulty: 'Easy',
  source: 'https://example.org',
  verified: true,
};
for (const invalid of [[], [{}], [{ ...q, verified: false }], [{ ...q, source: 'missing' }]])
  assert.throws(() => review(invalid));
assert.equal(parseJson(JSON.stringify(review([q])), 'test.json').questions[0].correctAnswer, 'Canberra');
assert.equal(splitBatches(readFileSync('database/youtube.sql', 'utf8')).length, 2);
// Check the installed driver's actual overrides without opening a SQL connection.
requirePreview('import', {});
for (const options of [{ commit: true }, { confirm: true }, { commit: true, confirm: true }])
  assert.throws(() => requirePreview('import', options), /dry run/);
assert.throws(() => requirePreview('download', {}), /dry run/);
const pool = new sql.ConnectionPool({ server: 'localhost', requestTimeout: 15_000 });
for (const owner of [pool, pool.transaction()]) {
  assert.equal(Reflect.get(importRequest(owner), 'overrides').requestTimeout, 300_000);
  assert.equal(Reflect.get(owner.request(), 'overrides').requestTimeout, undefined);
}
const another = { ...item, id: '7J3IMasRxJc' };
const next = { ...item, id: 'CKRQh9i1cn0' };
assert.deepEqual(takeNew([item, another, another, next], [id], 1), [another]);
assert.deepEqual(takeNew([item, another, another, next], [id], 20), [another, next]);
assert.deepEqual(takeNew([item], [id], 20), []);
const done = { VideoId: id, Analysis: 'Analysed' };
const pending = { VideoId: another.id, Analysis: 'Analysing' };
assert.deepEqual(pendingFiles([done], []), []);
assert.throws(() => pendingFiles([], []));
assert.throws(() => pendingFiles([pending], [id + '.json']));
assert.throws(() => pendingFiles([{ ...pending, Analysis: 'Waiting' }], []));
assert.deepEqual(pendingFiles([done, pending], [another.id + '.json', next.id + '.json']), [
  { id: another.id, path: 'youtube-imports/' + another.id + '.json' },
]);
assert.throws(() => batchId(''));
assert.throws(() => batchId('3'));
const batch = '9138313e-5fb1-44f9-b5a9-f3ca16ce3913';
assert.equal(batchId(batch), batch);
const defaults = { GapSeconds: 30, HourCap: 40, DayCap: 150, BatchSize: 20, RestMinutes: 15 };
const limits = tighten(defaults);
assert.deepEqual(limits, { GapSeconds: 180, HourCap: 10, DayCap: 40, BatchSize: 5, RestMinutes: 30 });
const strict = { GapSeconds: 360, HourCap: 4, DayCap: 15, BatchSize: 2, RestMinutes: 60 };
assert.deepEqual(tighten(strict), strict);
assert.deepEqual(tighten(limits), limits);
assert.equal(blockDelay(defaults, 600), 600);
assert.equal(blockDelay(limits, 0), 86400);
assert.equal(blockDelay(limits, 600), 86400);
assert.equal(blockDelay(strict, 120000), 120000);
console.log('YouTube offline checks passed');
