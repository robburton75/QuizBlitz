/**
 * Generates a sample batch of quiz JSON files plus a manifest for
 * `npm run batch`. It stands in for the future SQL export: it reads a question
 * bank and engagement copy (both plain JSON in /batch) and writes one quiz
 * file per video, choosing questions, hooks and CTAs, a theme file and a
 * question count for each.
 *
 *   npm run batch:generate                         100 quizzes -> batch/sample-100/
 *   npm run batch:generate -- --count 25 --out batch/my-batch --seed 7
 *
 * Output is deterministic for a given --seed, so re-running produces the same files.
 */
import fs from 'node:fs';
import path from 'node:path';
import type { QuizQuestion, QuizVideo } from '../src/types';
import { PROJECT_ROOT, readJson } from './lib/content';

interface QuestionBank {
  [themeId: string]: { category: string; questions: QuizQuestion[] };
}

interface EngagementCopy {
  difficulties: string[];
  hooks: string[];
  subHooks: string[];
  closingMessages: string[];
  closingSubMessages: string[];
  callsToAction: string[];
}

/** Mix of question counts across the batch: mostly 3, some 5, a few 10. */
const COUNT_WEIGHTS: Array<[number, number]> = [
  [3, 0.7],
  [5, 0.2],
  [10, 0.1],
];

const parseArgs = (argv: string[]) => {
  const options = { count: 100, out: path.join('batch', 'sample-100'), seed: 42 };
  for (let i = 0; i < argv.length; i++) {
    const value = argv[i + 1];
    switch (argv[i]) {
      case '--count':
        options.count = Number(value);
        i++;
        break;
      case '--out':
        options.out = value;
        i++;
        break;
      case '--seed':
        options.seed = Number(value);
        i++;
        break;
      default:
        throw new Error(`Unknown argument: ${argv[i]}`);
    }
  }
  if (!Number.isInteger(options.count) || options.count < 1) throw new Error('--count must be a whole number >= 1');
  return options;
};

/** Small seeded PRNG (mulberry32) so generated batches are reproducible. */
const createRandom = (seed: number) => {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

const main = () => {
  const options = parseArgs(process.argv.slice(2));
  const random = createRandom(options.seed);
  const pick = <T>(items: T[]): T => items[Math.floor(random() * items.length)];
  const shuffle = <T>(items: T[]): T[] => {
    const copy = [...items];
    for (let i = copy.length - 1; i > 0; i--) {
      const j = Math.floor(random() * (i + 1));
      [copy[i], copy[j]] = [copy[j], copy[i]];
    }
    return copy;
  };
  const pickCount = (): number => {
    const r = random();
    let total = 0;
    for (const [count, weight] of COUNT_WEIGHTS) {
      total += weight;
      if (r < total) return count;
    }
    return COUNT_WEIGHTS[0][0];
  };

  const bank = readJson(path.join(PROJECT_ROOT, 'batch', 'question-bank.json')) as QuestionBank;
  const copy = readJson(path.join(PROJECT_ROOT, 'batch', 'engagement-copy.json')) as EngagementCopy;
  const themeIds = Object.keys(bank);

  const outDir = path.resolve(process.cwd(), options.out);
  const quizDir = path.join(outDir, 'quizzes');
  fs.rmSync(quizDir, { recursive: true, force: true });
  fs.mkdirSync(quizDir, { recursive: true });

  const jobs = [];
  for (let n = 1; n <= options.count; n++) {
    const themeId = themeIds[(n - 1) % themeIds.length];
    const { category, questions } = bank[themeId];
    const count = Math.min(pickCount(), questions.length);
    const fill = (template: string) =>
      template
        .replace(/\{category\}/g, category)
        .replace(/\{categoryLower\}/g, category.toLowerCase())
        .replace(/\{count\}/g, String(count));

    // Shuffle the answer order too, so the correct answer isn't always in the same slot.
    const chosen = shuffle(questions)
      .slice(0, count)
      .map((q) => ({ ...q, options: shuffle(q.options) }));

    const id = `quiz-${String(n).padStart(3, '0')}`;
    const subHook = fill(pick(copy.subHooks));
    const quiz: QuizVideo = {
      id,
      category,
      difficulty: pick(copy.difficulties),
      intro: { hook: fill(pick(copy.hooks)), ...(subHook ? { subHook } : {}) },
      questions: chosen,
      outro: {
        closingMessage: fill(pick(copy.closingMessages)),
        closingSubMessage: fill(pick(copy.closingSubMessages)),
        callToAction: fill(pick(copy.callsToAction)),
      },
    };
    const quizFile = path.join(quizDir, `${id}.json`);
    fs.writeFileSync(quizFile, `${JSON.stringify(quiz, null, 2)}\n`);

    jobs.push({
      outputName: id,
      quiz: path.relative(outDir, quizFile).split(path.sep).join('/'),
      // Themes are referenced by file path to show that any theme file can be used.
      theme: path.relative(outDir, path.join(PROJECT_ROOT, 'themes', `${themeId}.json`)).split(path.sep).join('/'),
    });
  }

  const manifest = {
    name: path.basename(outDir),
    outputDir: path.relative(outDir, path.join(PROJECT_ROOT, 'out', 'batch', path.basename(outDir))).split(path.sep).join('/'),
    config: path.relative(outDir, path.join(PROJECT_ROOT, 'config', 'video.config.json')).split(path.sep).join('/'),
    jobs,
  };
  fs.writeFileSync(path.join(outDir, 'manifest.json'), `${JSON.stringify(manifest, null, 2)}\n`);

  const byCount = jobs.reduce<Record<number, number>>((acc, _job, i) => {
    const quiz = readJson(path.join(quizDir, `quiz-${String(i + 1).padStart(3, '0')}.json`)) as QuizVideo;
    acc[quiz.questions.length] = (acc[quiz.questions.length] ?? 0) + 1;
    return acc;
  }, {});
  console.log(`Wrote ${jobs.length} quizzes and manifest.json to ${path.relative(process.cwd(), outDir)}/`);
  console.log(`Question counts: ${Object.entries(byCount).map(([c, k]) => `${k} x ${c}`).join(', ')}`);
  console.log(`Render them with: npm run batch -- --manifest ${path.relative(process.cwd(), path.join(outDir, 'manifest.json'))}`);
};

main();
