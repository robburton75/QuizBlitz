import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { source, select, review, outcome } from './core';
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
console.log('YouTube offline checks passed');
