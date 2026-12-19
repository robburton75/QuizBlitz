/**
 * npm run produce:test - checks the production schedule and publishing metadata (no database, no rendering).
 * The database steps of npm run produce use the existing procedures, which npm run db:test covers.
 */
import assert from 'node:assert/strict';
import type { QuizVideo, Theme } from '../../src/types';
import { buildTimeline } from '../../src/utils/timeline';
import { loadConfig, loadThemes } from '../lib/content';
import { buildPosts, hashtagsFor, youtubeChapters } from './metadata';
import {
  buildSlots,
  categoryOrder,
  loadProductionConfig,
  localToUtc,
  validateProductionConfig,
  videoName,
  weekdayOf,
  type ProductionConfig,
} from './schedule';

const tests: Array<[string, () => void]> = [];
const test = (name: string, fn: () => void) => tests.push([name, fn]);

const cfg: ProductionConfig = {
  timezone: 'Europe/London',
  categories: ['GEOGRAPHY', 'HISTORY', 'SCIENCE', 'SPORT'],
  formats: {
    short3: { questions: 3, platforms: ['TIKTOK'], postTimes: ['18:00', '12:00'] },
    short5: { questions: 5, platforms: ['TIKTOK'], postTimes: ['20:00'] },
    long10: { questions: 10, platforms: ['YOUTUBE'], postTimes: ['17:00'], weekdays: ['Sun'], categories: ['GEOGRAPHY', 'HISTORY'] },
  },
};

test('the shipped production config is valid', () => {
  const real = loadProductionConfig();
  assert.ok(real.formats.short3 && real.formats.short5 && real.formats.long10);
  assert.deepEqual(real.formats.long10.platforms, ['YOUTUBE']);
});

test('the 10-question format renders widescreen 1920x1080, the shorts vertical', () => {
  const real = loadProductionConfig();
  const long = loadConfig(undefined, real.formats.long10.configOverrides);
  assert.equal(long.video.width, 1920);
  assert.equal(long.video.height, 1080);
  const short = loadConfig(undefined, real.formats.short3.configOverrides);
  assert.ok(short.video.height > short.video.width);
});

test('slots: daily shorts, weekly long quiz, posting order', () => {
  const slots = buildSlots(cfg, { start: '2026-12-21', days: 7 });
  assert.equal(slots.filter((s) => s.format === 'short3').length, 14);
  assert.equal(slots.filter((s) => s.format === 'short5').length, 7);
  const long = slots.filter((s) => s.format === 'long10');
  assert.equal(long.length, 1);
  assert.equal(weekdayOf(long[0].date), 'Sun');
  assert.equal(long[0].date, '2026-12-27');
  const times = slots.map((s) => s.postAtUtc);
  assert.deepEqual(times, [...times].sort());
  assert.equal(slots[0].slotKey, 'short3-20261221-1');
  assert.equal(slots[0].time, '12:00');
});

test('slots: the same slot gets the same first category however the range is cut', () => {
  const week = buildSlots(cfg, { start: '2026-12-21', days: 7 });
  const oneDay = buildSlots(cfg, { start: '2026-12-24', days: 1 });
  for (const s of oneDay) assert.deepEqual(s.categories, week.find((w) => w.slotKey === s.slotKey)?.categories);
});

test('slots: one day covers different categories first where it can', () => {
  for (const date of ['2026-12-21', '2026-12-22', '2026-12-23']) {
    const firsts = buildSlots(cfg, { start: date, days: 1 }).map((s) => s.categories[0]);
    assert.equal(new Set(firsts).size, firsts.length, `${date}: ${firsts.join(',')}`);
  }
});

test('slots: every category comes round, and fallbacks list every category once', () => {
  const firsts = buildSlots(cfg, { start: '2026-12-21', days: 4, formats: ['short3'] }).map((s) => s.categories[0]);
  assert.deepEqual(new Set(firsts), new Set(cfg.categories));
  for (const s of buildSlots(cfg, { start: '2026-12-21', days: 3 })) {
    const list = s.formatConfig.categories ?? cfg.categories;
    assert.deepEqual([...s.categories].sort(), [...list].sort());
  }
  assert.deepEqual(categoryOrder(['A', 'B', 'C'], 4), ['B', 'C', 'A']);
  assert.deepEqual(categoryOrder(['A', 'B', 'C'], -1), ['C', 'A', 'B']);
});

test('slots: --formats filter and unknown format', () => {
  assert.ok(buildSlots(cfg, { start: '2026-12-21', days: 7, formats: ['long10'] }).every((s) => s.format === 'long10'));
  assert.throws(() => buildSlots(cfg, { start: '2026-12-21', days: 1, formats: ['nope'] }), /Unknown format/);
});

test('local posting times convert to UTC across daylight saving', () => {
  assert.equal(localToUtc('2026-12-21', '18:00', 'Europe/London'), '2026-12-21T18:00:00Z');
  assert.equal(localToUtc('2026-07-01', '18:00', 'Europe/London'), '2026-07-01T17:00:00Z');
  assert.equal(localToUtc('2026-03-29', '12:00', 'Europe/London'), '2026-03-29T11:00:00Z'); // changeover day
  assert.equal(localToUtc('2026-12-21', '09:30', 'America/New_York'), '2026-12-21T14:30:00Z');
});

test('video names', () => {
  assert.equal(videoName('short3-20261221-1', 'GENERAL_KNOWLEDGE'), 'short3-20261221-1-generalknowledge');
  assert.equal(videoName('short3-20261221-1', 'Food & Drink', 2), 'short3-20261221-1-fooddrink-r2');
});

test('config validation', () => {
  const bad = (patch: object, re: RegExp) =>
    assert.throws(() => validateProductionConfig({ ...cfg, ...patch } as ProductionConfig), re);
  bad({ timezone: 'Mars/Base' }, /time zone/);
  bad({ categories: [] }, /categories/);
  bad({ formats: { 'Short-3': cfg.formats.short3 } }, /format id/);
  bad({ formats: { a: { ...cfg.formats.short3, postTimes: ['25:00'] } } }, /HH:MM/);
  bad({ formats: { a: { ...cfg.formats.short3, weekdays: ['Funday'] } } }, /weekdays/);
});

const sampleQuiz = (count: number): QuizVideo => ({
  id: 'test',
  category: 'Geography',
  difficulty: 'Medium',
  intro: { hook: 'Only Geniuses Get All Of These Right', subHook: 'No Googling' },
  questions: Array.from({ length: count }, (_, i) => ({
    question: `Question ${i + 1}?`,
    options: ['A', 'B', 'C'],
    correctAnswer: 'B',
  })),
  outro: { closingMessage: 'How did you do?', closingSubMessage: 'Tell us in the comments', callToAction: 'Follow for more' },
});

test('hashtags: platform extras first, de-duplicated, capped', () => {
  const captions = { hashtags: ['quiz', 'trivia', 'Quiz'], categoryHashtags: { Geography: ['geography'] } };
  assert.deepEqual(hashtagsFor('Geography', captions, { maxHashtags: 3, extraHashtags: ['shorts'] }), ['shorts', 'geography', 'quiz']);
  assert.deepEqual(hashtagsFor('Film', captions), ['filmquiz', 'quiz', 'trivia']);
});

test('posts: titles for YouTube only, no answers in captions, chapters for the 10-question video', () => {
  const config = loadConfig();
  const theme = Object.values(loadThemes())[0] as Theme;
  const captions = loadProductionConfig().captions ?? {};
  const quiz10 = sampleQuiz(10);
  quiz10.questions[0].correctAnswer = 'Antananarivo';
  quiz10.questions[0].options = ['Antananarivo', 'Nairobi', 'Lusaka'];
  const timeline = buildTimeline(quiz10, theme, config);
  const posts = buildPosts({ quiz: quiz10, platforms: ['YOUTUBE', 'TIKTOK', 'INSTAGRAM_REELS'], captions, timeline, fps: config.video.fps });
  const [yt, tt, ig] = posts;
  assert.ok(yt.title && yt.title.length <= 100);
  assert.equal(tt.title, undefined);
  assert.equal(yt.chapters?.length, 10);
  assert.equal(yt.chapters?.[0], '0:00 Question 1');
  for (const p of posts) assert.ok(!p.caption.includes('Antananarivo'), `${p.platform} caption leaks an answer`);
  assert.ok(ig.hashtags.length <= 5);

  const quiz3 = sampleQuiz(3);
  const shorts = buildPosts({ quiz: quiz3, platforms: ['YOUTUBE_SHORTS'], captions, timeline: buildTimeline(quiz3, theme, config), fps: config.video.fps });
  assert.equal(shorts[0].chapters, undefined);
  assert.ok(shorts[0].hashtags.includes('shorts'));
});

test('chapters: none when a chapter would be under 10 seconds', () => {
  const config = loadConfig();
  const theme = Object.values(loadThemes())[0] as Theme;
  const quiz = sampleQuiz(5);
  quiz.questions.forEach((q) => Object.assign(q, { timerSeconds: 2, revealSeconds: 2 }));
  assert.deepEqual(youtubeChapters(buildTimeline(quiz, theme, config), config.video.fps), []);
});

let failed = 0;
for (const [name, fn] of tests) {
  try {
    fn();
    console.log(`  ok   ${name}`);
  } catch (err) {
    failed++;
    console.log(`  FAIL ${name}\n       ${(err as Error).message}`);
  }
}
console.log(`\n${tests.length - failed} of ${tests.length} checks passed.`);
process.exit(failed ? 1 : 0);
