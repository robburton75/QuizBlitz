# QuizBlitz video generator

A data-driven [Remotion](https://www.remotion.dev) + TypeScript platform that turns JSON into animated
vertical (1080 x 1920) quiz videos for TikTok, YouTube Shorts, Instagram Reels and Facebook Reels.

The renderer contains **no copy, colours, fonts, categories, animation choices or branding**. A video is
the combination of three JSON documents:

| Document | Where | Decides |
| --- | --- | --- |
| Quiz data | `data/*.json` (or inline in a job) | Hook, questions, answers, explanations, fun facts, closing copy, CTA |
| Theme | `themes/*.json` | Colours, fonts, logo, background, music, countdown style, reveal animation |
| Global config | `config/video.config.json` | Timing, font sizing rules, logo visibility, animation preferences, audio, safe areas, UI labels |

## Quick start

```bash
npm install
npm run dev        # Remotion Studio with live preview of every quiz and theme
npm run render     # renders every quiz in data/ to out/<id>.mp4
```

Requires Node 18.17+. On first render Remotion downloads Chrome Headless Shell automatically.

## Commands

| Command | What it does |
| --- | --- |
| `npm run dev` | Opens Remotion Studio. Compositions: `QuizVideo` (generic), `Quiz-<id>` (one per data file), `Theme-<id>` (first quiz in every theme) |
| `npm run render` | Renders all quizzes in `data/` to `out/` |
| `npm run render -- --quiz path/to/quiz.json --theme path/to/theme.json` | Renders one quiz from JSON files |
| `npm run render -- --job jobs/example-jobs.json` | Renders the jobs in a job file |
| `npm run render:stills -- --quiz path/to/quiz.json` | One PNG per scene instead of an MP4 (fast visual check) |
| `npm run batch -- --manifest path/to/manifest.json` | Batch render with resume, error handling and a report |
| `npm run batch -- --quiz-dir path/to/folder` | Batch render every quiz JSON file in a folder |
| `npm run batch:generate` | Generates 100 sample quizzes plus a manifest in `batch/sample-100/` |
| `npm run batch:sample` | Renders those 100 sample videos (or `./batch/render-sample-100.sh`) |
| `npm run validate` | Validates all config, themes, quizzes, jobs and music files without rendering |
| `npm run music:compose` | Rebuilds the background-music library in `public/assets/music/` from code ([Background music](#background-music)) |
| `npm run produce -- --start <date> --days 7` | **Database to publish-ready videos in one go** ([Producing videos](#producing-videos-from-the-database)) |
| `npm run produce:test` | Checks the production schedule and captions |
| `npm run typecheck` | `tsc --noEmit` |

Every script prints its full options with `--help`.

## Rendering from JSON file paths

Quiz data, theme data and config can all be supplied as JSON file paths. Nothing has to live inside the
project folders:

```bash
npm run render -- --quiz /exports/2026-12-10/quiz.json \
                  --theme /brand/themes/christmas.json \
                  --config /brand/video.config.json \
                  --name christmas-special --out /videos
```

| Option | Accepts |
| --- | --- |
| `--quiz` | A quiz JSON file path, or an id from `data/` |
| `--theme` | A theme JSON file path, or a theme id from `themes/` (or `--themes-dir`). Omitted: picked from the quiz's `theme` or `category` |
| `--config` | A config JSON file path (default `config/video.config.json`) |
| `--themes-dir` | A folder of theme JSON files to look theme ids up in |

A quiz file can also name its theme file directly with `"theme": "../themes/christmas.json"` (relative to
the quiz file). Relative paths in job files and manifests resolve against the job/manifest file's folder,
then the current folder.

Plain Remotion CLI works too, with one self-contained props file:

```bash
npx remotion render QuizVideo out/my-video.mp4 --props=./my-props.json
# my-props.json = { "quiz": {...}, "theme": {...}, "config": {...} }
```

## Batch rendering (100+ videos)

`scripts/batch-render.ts` renders a whole batch unattended:

- **Validates everything first.** Invalid quizzes are listed with the exact problem and skipped, and the
  rest still render (or use `--stop-on-error`). `--dry-run` only validates and prints the plan.
- **Resumes.** Finished videos are skipped on the next run, so an interrupted batch picks up where it
  stopped (`--force` re-renders). Videos are written under a temporary name and renamed when complete,
  so a half-written file is never mistaken for a finished one.
- **Reports.** `batch-report.json` in the output folder is updated after every video with the status,
  source file, theme, question count, video length, render time and any error. The command exits with
  code 1 if anything failed, for CI and schedulers.
- **Subsets.** `--limit 5`, `--start 20`, `--only quiz-003,quiz-017`.

Manifest format (paths relative to the manifest file):

```json
{
  "name": "december-week-2",
  "outputDir": "../../out/december-week-2",
  "config": "../../config/video.config.json",
  "defaults": { "configOverrides": { "branding": { "handle": "@quizblitz" } } },
  "jobs": [
    { "outputName": "quiz-001", "quiz": "quizzes/quiz-001.json", "theme": "../../themes/geography.json" },
    { "outputName": "quiz-002", "quiz": { "category": "Sport", "...": "inline quiz" }, "theme": "sport" }
  ]
}
```

### The 100-video sample

`npm run batch:generate` stands in for a future SQL export. It reads `batch/question-bank.json` (60
questions across the 5 themes) and `batch/engagement-copy.json` (hooks, sub-hooks, closing lines and CTAs)
and writes `batch/sample-100/quizzes/quiz-001.json` to `quiz-100.json` plus `manifest.json`. Each quiz gets
a theme file, a question count (69 x 3, 19 x 5, 12 x 10), shuffled answer order and randomly chosen
engagement copy. It is reproducible with `--seed`, and `--count` / `--out` make other batch sizes.

The generated files are committed, so `npm run batch:sample` works straight away. All 100 videos add up
to about 1 h 34 min of footage. Render time depends heavily on the machine and theme: on a small 4-core
cloud machine with one browser tab, a 42-second video took 2 to 9 minutes (the blurred bokeh and parchment
backgrounds are the slowest). A desktop with more cores, Remotion's own Headless Shell and a higher
`--concurrency` is much faster. Run `--limit 5` first to measure your machine.

### From the SQL Server question bank

`database/` holds a SQL Server question bank with file import, duplicate detection, usage history and
cooldowns. `npm run db:export` plans videos from it and writes quiz files plus a manifest in the same format,
so it replaces the sample generator. See [database/README.md](database/README.md).

| Command | What it does |
| --- | --- |
| `npm run db:build` | Creates or upgrades the database |
| `npm run db:ingest -- <files or folders>` | Imports question files (`--dry-run` to check first) |
| `npm run factcheck` | Checks questions against Wikidata, MusicBrainz, TMDb/OMDb, REST Countries and Jolpica F1 ([database/FACTCHECK.md](database/FACTCHECK.md)) |
| `npm run db:export -- --start <date> --days 7 --per-day 3` | Plans videos, fact-checks every question again (swapping any that fail), writes quiz JSON + manifest |
| `npm run db:sync -- <batch-report.json>` | Records rendered / failed videos |
| `npm run db:test` | End-to-end test against a scratch database |

## Producing videos from the database

`npm run produce` runs the whole chain: it picks questions from the question bank, fills the quiz
templates, renders the MP4s and packs everything needed to post them. It reads the database only through
its existing procedures and views (`video.usp_PlanVideo`, `video.usp_GetVideoJson`, `video.usp_SetVideoStatus`,
`video.vVideoSummary`) and posts nothing.

```bash
npm run produce -- --start 2026-12-21 --days 7              # a week of videos, rendered and packaged
npm run produce -- --start 2026-12-21 --days 7 --dry-run    # just show the slots
npm run produce -- --start 2026-12-21 --days 7 --plan-only  # select + quiz JSON, render later
npm run produce -- --start 2026-12-21 --days 7 --formats long10
```

**What gets made** is set in `config/production.config.json`:

| Format | Questions | Length | Platforms | Default schedule (Europe/London) |
| --- | --- | --- | --- | --- |
| `short3` | 3 | 42 s | YouTube Shorts, TikTok, Instagram Reels, Facebook Reels | every day, 12:00 and 18:00 |
| `short5` | 5 | 67 s | YouTube Shorts, TikTok, Instagram Reels, Facebook Reels | every day, 20:00 |
| `long10` | 10 | 122 s | YouTube (1920 x 1080 widescreen) | Sundays, 17:00 |

The 10-question quiz is rendered widescreen, because YouTube files any vertical video of up to 3 minutes as
a Short. Its format sets `configOverrides` (`video.width` 1920, `video.height` 1080 and a smaller safe area);
any format can override the video config the same way. In widescreen the question screen puts the question
and timer on the left and the options on the right, and the answer screen puts the answer on the left and
the explanation and fun fact on the right. Portrait videos look exactly as before.

That is 22 videos a week. Change the times, days (`weekdays`), category lists, difficulty, theme or
platforms per format there; add a format by adding an entry (its id starts every video name).

**Steps** (all safe to run again):

1. **Slots.** Every posting time in the date range is a slot, named `<format>-<yyyymmdd>-<n>`. Categories
   take turns in a rotation counted from the calendar, so the same slot always gets the same first choice,
   and one day's videos start on different categories.
2. **Select.** `video.usp_PlanVideo` picks the questions (cooldowns, no repeated answers or Related
   questions, least used first). A category without enough eligible questions falls back to the next one,
   avoiding categories the day already has. The video is named `<slot>-<category>`, e.g.
   `short3-20261221-1-geography`. A slot that already has a video from an earlier run keeps it.
3. **Check.** The build-time fact check (`config/factcheck.config.json`, or `--factcheck`) swaps questions a
   source disagrees with. A video it drops is planned again.
4. **Fill.** `video.usp_GetVideoJson` gives the quiz JSON, checked by the renderer's own validator, in
   `batch/<batch>/quizzes/`. If the database refuses to export a planned video (for example a question has
   since been held for review), that video is cancelled, which frees its questions, and the slot is planned
   again.
5. **Render.** `npm run batch` renders the manifest in posting order, so the music rotation never gives two
   neighbouring posts the same track. Finished videos are skipped on a re-run.
6. **Record.** Each video is marked Rendered or Failed in the database.
7. **Package.** `out/publish/<batch>/`:

```
out/publish/produce-2026-12-21-7d/
├── publish-queue.csv        every post in posting order: local + UTC time, platform, file, title, caption
├── publish-queue.json       the same as JSON, for a future uploader
├── production-report.json   every slot: video, category, status, fallbacks and replans
└── short3-20261221-1-geography/
    ├── video.mp4            H.264 with music: 1080 x 1920 (shorts) or 1920 x 1080 (long10)
    ├── cover.jpg            the hook screen, for a cover or thumbnail
    ├── metadata.json        format, duration, music track, posting time, per-platform posts, answer key
    ├── youtube_shorts.txt   title + description
    ├── tiktok.txt  instagram_reels.txt  facebook_reels.txt   captions
```

Captions never give answers away (the answer key is only in `metadata.json`). Hashtags are capped per
platform (`captions.platforms.<PLATFORM>.maxHashtags`): Instagram allows at most 5 per post since December
2025, so it gets 5. The 10-question YouTube description lists chapters (`0:00 Question 1` ...), one per
question, because YouTube needs each chapter to be at least 10 seconds.

Batch name: `produce-<start>-<days>d` (`--name` to change it). `--force` renders again even where a video
file already exists (for example after changing a layout). Exit code 1 if any slot needs attention, so
it can run from a scheduler. `--concurrency n` and `REMOTION_BROWSER_EXECUTABLE` work as for `npm run batch`.

## Using a local Chrome

If the render machine cannot download Chrome Headless Shell, point Remotion at an installed Chrome:

```bash
REMOTION_BROWSER_EXECUTABLE=/usr/bin/google-chrome npm run render -- --concurrency 1
```

With a full desktop Chrome (rather than Headless Shell) on a busy machine, parallel tabs can occasionally
drop parts of a frame. `--concurrency 1` avoids that.

## Video flow

Intro, then Question 1, Answer 1, ... Question N, Answer N, then Closing.
3, 5 and 10 question quizzes are supported out of the box. The count is simply the number of entries in
the quiz's `questions` array; the timeline, progress indicator and "Question N of M" label adapt
automatically.

### Question counts and timing (all in `config/video.config.json`)

| Setting | Default | Purpose |
| --- | --- | --- |
| `questions.allowedCounts` | `[3, 5, 10]` | Counts the renderer accepts. Others fail validation. Use `[]` to allow any count |
| `timing` | see below | Base timing (used for 3 questions) |
| `timingByQuestionCount.<count>` | `"5"` and `"10"` profiles | Timing overrides merged over `timing` for that question count |

| | 3 questions | 5 questions | 10 questions |
| --- | --- | --- | --- |
| Intro | 3.5 s | 3.5 s | 3 s |
| Read time before countdown | 1.5 s | 1.5 s | 1.2 s |
| Countdown | 5 s | 5 s | 5 s |
| Answer reveal (explanation + fun fact) | 4.5 s | 5 s | 5 s |
| Closing | 5 s | 4.5 s | 4 s |
| **Total** | **42.4 s** | **67 s** | **122 s** |

All three lengths fit current platform limits: YouTube Shorts allows up to 3 minutes (60 seconds if it
uses licensed music; the bundled music is original), Instagram stops recommending Reels to non-followers
past about 3 minutes, TikTok allows 10 minutes in-app, and Facebook Reels has no fixed maximum since
June 2025. Shorter videos tend to get better completion rates, so the profiles are easy to tighten.

Any timing key (`introSeconds`, `questionLeadInSeconds`, `timerSeconds`, `answerRevealSeconds`,
`outroSeconds`, `transitionSeconds`) can go in a profile. To support another count, e.g. 7, add `7` to
`allowedCounts` and optionally a `"7"` profile. Per-question `timerSeconds` / `revealSeconds` in the quiz
data still win over everything, and render jobs can override any of this via `configOverrides`.

The closing screen never shows scores, answer counts or performance tracking.

## Background music

Every video gets instrumental background music (no narration), mixed into the MP4 at render time. It
fades in over the first second, fades out over the last 2.5 seconds, and comes from a rotating library
of five original tracks in `public/assets/music/`:

| Track id | Style | Tempo |
| --- | --- | --- |
| `bolt-rush` | Bright four-on-the-floor pop | 120 BPM |
| `tick-tock` | Ticking clock, game-show tension | 126 BPM |
| `neon-drive` | Retro synthwave | 100 BPM |
| `study-break` | Laid-back lo-fi | 84 BPM |
| `puzzle-pieces` | Playful pizzicato and marimba | 112 BPM |

The tracks were composed for QuizBlitz in code (`scripts/music/`), so they are royalty free, cleared
for commercial use on YouTube, Facebook, Instagram and TikTok, and not registered with Content ID or any
other matching system. Sources and licence: [`public/assets/music/LICENSE.md`](public/assets/music/LICENSE.md).
Each track is about 2:15 and loudness-matched, so the 3, 5 and 10-question videos never loop or jump
in volume.

**How a track is chosen** (`config/video.config.json` → `audio`):

| Setting | Default | Meaning |
| --- | --- | --- |
| `enableMusic` | `true` | `false` renders silent videos |
| `musicVolume` | `0.7` | 0-1. The tracks are mastered at -16 LUFS, so 0.7 lands around -19 LUFS: present, but not tiring for a video with no voice |
| `fadeInSeconds` / `fadeOutSeconds` | `1` / `2.5` | Fades at the start and end of every video |
| `musicSelection` | `"rotate"` | `"rotate"`: take turns through `musicLibrary`. `"theme"`: always use the theme's `assets.music` |
| `musicLibrary` | 5 tracks | `{ "id", "file", "title" }` entries. Add or remove tracks here |

- **Batches** (`npm run batch`) take turns through the library in manifest order: every 5 videos use all
  5 tracks once, in a fresh order each round. Consecutive videos, such as one day's posts, never share a
  track, and a category never gets stuck on one track. The starting point depends on the batch name, so
  each week doesn't open the same way. A video keeps its track on resumed runs and with `--only`.
- **`npm run render`** takes turns in job-file or `data/` order.
- **Studio and plain `npx remotion render`** pick a track from the quiz id, so a quiz always gets the
  same one.
- **Pin a track** for one video with `"music": "neon-drive"` in its job (or a file path / URL), or for a
  whole batch in the manifest's `defaults`.
- The chosen track is printed by the render scripts and recorded as `music` in `batch-report.json`.

## Folder structure

```
.
├── config/
│   └── video.config.json        global timing (+ per-question-count profiles), allowed question counts, typography rules, branding, animation, audio, layout, labels
├── data/                        sample quizzes (each file shows up in the Studio automatically)
│   ├── geography-quiz.json          3 questions
│   ├── science-quiz.json            3 questions
│   ├── sports-quiz.json             3 questions
│   ├── history-5-quiz.json          5 questions
│   └── generalknowledge-10-quiz.json 10 questions
├── batch/
│   ├── question-bank.json       60 questions used to generate sample batches
│   ├── engagement-copy.json     hooks, sub-hooks, closing lines and CTAs for generated quizzes
│   ├── render-sample-100.sh     unattended wrapper: generate (if needed) + render the 100 sample
│   └── sample-100/              generated: manifest.json + quizzes/quiz-001.json ... quiz-100.json
├── jobs/
│   └── example-jobs.json        automation format: inline quizzes, theme choice, config overrides
├── themes/                      one JSON per theme; file name = theme id
│   ├── geography.json
│   ├── history.json
│   ├── science.json
│   ├── sport.json
│   └── generalknowledge.json
├── public/                      static assets referenced by themes (paths are relative to public/)
│   ├── assets/backgrounds/      background images
│   ├── assets/logos/            logos
│   ├── assets/music/            background-music library (5 original tracks) + LICENSE.md
│   └── fonts/                   self-hosted font files (SIL Open Font License, licences included)
├── scripts/
│   ├── lib/content.ts           loads + validates quiz/theme/config JSON (paths, ids or inline), resolves jobs
│   ├── lib/renderer.ts          bundles once, renders a job to MP4 or per-scene PNG stills
│   ├── render.ts                render one quiz, a job file or all of data/
│   ├── batch-render.ts          batch renderer: manifest or folder, resume, report, error handling
│   ├── generate-sample-batch.ts builds N sample quizzes + manifest from the question bank
│   ├── music/                   composes the background-music library (synth.ts + compose.ts)
│   └── validate.ts              content validation
├── src/
│   ├── index.ts                 Remotion entry point
│   ├── Root.tsx                 registers compositions; duration comes from the data (calculateMetadata)
│   ├── registry.ts              auto-discovers themes/ and data/ for the Studio
│   ├── config/index.ts          bundled default config
│   ├── components/
│   │   ├── QuizComposition.tsx  top-level video: timeline, background, music
│   │   ├── ThemeProvider.tsx    theme context, CSS variables, font loading
│   │   ├── AnimatedBackground.tsx  solid / gradient / image + particles / bokeh / grid / waves
│   │   ├── IntroScreen.tsx
│   │   ├── QuestionScreen.tsx
│   │   ├── QuestionHeader.tsx   "Question N of M" + progress
│   │   ├── CountdownTimer.tsx   circular / numeric / progress-ring
│   │   ├── AnswerReveal.tsx     fade / slide / scale
│   │   ├── ClosingScreen.tsx
│   │   ├── ProgressIndicator.tsx
│   │   ├── LogoOverlay.tsx      corner logo + hero logo
│   │   ├── SceneContainer.tsx   scene transitions + safe-area padding
│   │   └── FittedText.tsx       auto-sized text that can't overflow
│   ├── styles/global.css        structure only; all values are CSS variables from the theme
│   ├── types/                   QuizVideo, Theme, VideoConfig, props, timeline types
│   └── utils/
│       ├── animation.ts         interpolate-based fade / slide / scale / pulse / easing
│       ├── timeline.ts          scene timing from config + data
│       ├── text.ts              canvas-measured text fitting, templates
│       ├── layout.ts            structural geometry shared by layout and text fitting
│       ├── validation.ts        runtime validation with path-based error messages
│       ├── themeResolver.ts     category -> theme id, label merging
│       ├── fonts.ts, assets.ts, merge.ts
└── remotion.config.ts
```

## Data models

```ts
interface QuizQuestion {
  question: string;
  options: string[];        // 3 recommended, 2-4 supported
  correctAnswer: string;    // must match one option exactly
  explanation: string;
  funFact?: string;         // optional, shown on the reveal screen
  timerSeconds?: number;    // optional per-question countdown
  revealSeconds?: number;   // optional per-question reveal length
}
interface IntroContent { hook: string; subHook?: string }
interface OutroContent { closingMessage: string; closingSubMessage?: string; callToAction?: string }
interface QuizVideo {
  category: string;
  difficulty: string;
  intro: IntroContent;
  questions: QuizQuestion[]; // 3, 5 or 10 by default (config.questions.allowedCounts)
  outro: OutroContent;
  id?: string;              // output file name
  theme?: string;           // theme id; defaults to the category ("General Knowledge" -> generalknowledge)
  labels?: Partial<LabelConfig>; // per-quiz UI text overrides (e.g. another language)
}
```

`Theme` has the specified `name`, `colors`, `fonts`, `animation` and `assets` blocks, plus optional
`background` (type `solid | gradient | image`, effect `none | particles | bokeh | grid | waves`, gradient
stops, overlay, intensity), `fonts.sources` (font files to load) and `shape.cornerRadius`.
`animation.countdownStyle` is `circular | numeric | progress-ring`; `animation.answerRevealStyle` (and
optional `entranceStyle`) is `fade | slide | scale`; `animation.transitionDuration` is in seconds.

See `src/types/` for the fully commented definitions.

## Text that fits any length

Every text block (hook, question, options, answer, explanation, fun fact, closing copy, CTA) is sized by
`FittedText`: it measures the real loaded font on a canvas and picks the largest size inside the
`config.typography.rules.<role>` bounds that fits the space left for it. Each screen budgets its height
top-down (long questions shrink, short hooks grow, options share one size, the timer gives up space if a
question needs it). Ellipsis is only a last resort for extreme input. For best results keep questions under
about 120 characters and options under about 40.

## Automation

The renderer only consumes JSON, so a future pipeline (e.g. SQL to JSON) either writes quiz JSON files
(rendered with `--quiz <file>` or `npm run batch -- --quiz-dir <folder>`) or a job file / batch manifest:

```json
[
  {
    "outputName": "2026-12-10-capitals",
    "theme": "geography",
    "quiz": { "category": "Geography", "difficulty": "Hard", "intro": {...}, "questions": [...], "outro": {...} },
    "configOverrides": { "timing": { "timerSeconds": 4 }, "branding": { "handle": "@yourbrand" } }
  }
]
```

- `quiz` can be inline JSON, a file path or an id from `data/`.
- `theme` can be a theme file path, a theme id, a full inline theme object, or omitted (picked from the category).
- `config` (optional) is a config file path; `configOverrides` is deep-merged into it.

Then `npm run render -- --job path/to/jobs.json`. Everything is validated before rendering, with
messages such as `quiz.questions[1].correctAnswer "Paris" is not one of the options`.

## Adding things

- **New theme:** add `themes/<id>.json` (copy an existing one). Put fonts in `public/fonts/`, images in
  `public/assets/`. Categories whose slug matches the file name use it automatically.
- **New quiz:** add `data/<id>.json`, or pass it inline in a job.
- **Brand:** the brand is QuizBlitz. The name lives in `config.branding.brandName`, the social handle in
  `config.branding.handle` (placeholder `@quizblitz`), the strapline in `config.branding.strapline`
  ("Think fast. Answer faster.", shown under the logo on the closing screen; remove it to hide it), and the
  logo images in each theme's `assets.logo`. Position, size and visibility are also under `branding`.
  Master logo files (square icon, wide lockups for dark and light backgrounds, SVG and PNG) are in `brand/`.
- **Other languages:** override `labels` per quiz or in the config.

## Assets

- Fonts are from Google Fonts via Fontsource, under the SIL Open Font License (licences in `public/fonts/`).
- The QuizBlitz "Bolt Q" logos use outlined text (no font needed to display them). The background images were made for
  this project and are free to use.
- The five background-music tracks are original compositions made for this project in `scripts/music/`, free
  for commercial use on every platform with no attribution (details in `public/assets/music/LICENSE.md`).
  Swap in your own branded assets by changing the theme JSON.
