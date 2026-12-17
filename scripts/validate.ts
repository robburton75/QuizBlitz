/**
 * Validates every theme, quiz, job and the global config without rendering.
 * Useful as a CI step or after an automated export:  npm run validate
 */
import fs from 'node:fs';
import path from 'node:path';
import { buildTimeline } from '../src/utils/timeline';
import { PROJECT_ROOT, loadConfig, loadJobFile, loadQuizzes, loadThemes, resolveJob } from './lib/content';

const main = () => {
  let failures = 0;
  const check = (label: string, fn: () => string | void) => {
    try {
      const info = fn();
      console.log(`  ok   ${label}${info ? `  (${info})` : ''}`);
    } catch (err) {
      failures++;
      console.log(`  FAIL ${label}\n${(err as Error).message.replace(/^/gm, '       ')}`);
    }
  };

  console.log('Config');
  check('config/video.config.json', () => void loadConfig());

  console.log('Themes');
  const themes = loadThemes();
  Object.entries(themes).forEach(([id, theme]) => check(`themes/${id}.json`, () => theme.name));

  // Audio files referenced by the music library and the themes must exist in /public.
  console.log('Music');
  const audioExists = (ref: string) => {
    if (/^(https?:|data:|blob:)/i.test(ref)) return;
    const file = path.join(PROJECT_ROOT, 'public', ref.replace(/^\/+/, '').replace(/^public\//, ''));
    if (!fs.existsSync(file)) throw new Error(`missing audio file public/${path.relative(path.join(PROJECT_ROOT, 'public'), file)}`);
  };
  const { audio } = loadConfig();
  (audio.musicLibrary ?? []).forEach((track) => check(`music library: ${track.id}`, () => (audioExists(track.file), track.file)));
  Object.entries(themes).forEach(([id, theme]) => {
    if (theme.assets.music) check(`themes/${id}.json music`, () => (audioExists(theme.assets.music!), theme.assets.music));
  });

  console.log('Quizzes');
  loadQuizzes().forEach((q) =>
    check(path.relative(PROJECT_ROOT, q.file), () => {
      const { props } = resolveJob({ quiz: q.file }, { themes });
      const t = buildTimeline(props.quiz, props.theme, props.config);
      return `theme: ${props.theme.name}, ${(t.durationInFrames / props.config.video.fps).toFixed(1)}s`;
    }),
  );

  const jobsDir = path.join(PROJECT_ROOT, 'jobs');
  if (fs.existsSync(jobsDir)) {
    console.log('Jobs');
    fs.readdirSync(jobsDir)
      .filter((f) => f.endsWith('.json'))
      .forEach((f) =>
        check(`jobs/${f}`, () => {
          const jobs = loadJobFile(path.join(jobsDir, f)).map((job) => resolveJob(job, { themes, baseDir: jobsDir }));
          return `${jobs.length} job(s): ${jobs.map((j) => `${j.name} [${j.props.theme.name}]`).join(', ')}`;
        }),
      );
  }

  if (failures) {
    console.error(`\n${failures} file(s) failed validation.`);
    process.exit(1);
  }
  console.log('\nAll content is valid.');
};

main();
