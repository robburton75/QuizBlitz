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
| `npm run render -- --quiz geography-quiz` | Renders one quiz (id or file path) |
| `npm run render -- --quiz science-quiz --theme history` | Forces a theme |
| `npm run render -- --job jobs/example-jobs.json` | Renders the jobs in a job file (the automation entry point) |
| `npm run render -- --out dist --concurrency 2` | Output folder / parallel browser tabs |
| `npm run render:stills` | Renders one PNG per scene for each quiz (fast visual QA / thumbnails) |
| `npm run validate` | Validates all config, themes, quizzes and jobs without rendering |
| `npm run typecheck` | `tsc --noEmit` |

Plain Remotion CLI works too, with any JSON produced elsewhere:

```bash
npx remotion render QuizVideo out/my-video.mp4 --props=./my-props.json
# my-props.json = { "quiz": {...}, "theme": {...}, "config": {...} }
```

### Using a local Chrome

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
│   ├── assets/music/            background music loops
│   └── fonts/                   self-hosted font files (SIL Open Font License, licences included)
├── scripts/
│   ├── lib/content.ts           loads + validates themes/data/config from disk, resolves render jobs
│   ├── render.ts                batch renderer (MP4 or stills)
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

The renderer only consumes JSON, so a future pipeline (e.g. SQL to JSON) just writes a job file:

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
- `theme` can be a theme id, a full inline theme object, or omitted (picked from the category).
- `configOverrides` is deep-merged into `config/video.config.json`.

Then `npm run render -- --job path/to/jobs.json`. Everything is validated before rendering, with
messages such as `quiz.questions[1].correctAnswer "Paris" is not one of the options`.

## Adding things

- **New theme:** add `themes/<id>.json` (copy an existing one). Put fonts in `public/fonts/`, images in
  `public/assets/`. Categories whose slug matches the file name use it automatically.
- **New quiz:** add `data/<id>.json`, or pass it inline in a job.
- **Brand:** the brand is QuizBlitz. The name lives in `config.branding.brandName`, the social handle in
  `config.branding.handle` (placeholder `@quizblitz`), and the logo images in each theme's `assets.logo`.
  Position, size and visibility are also under `branding`.
- **Other languages:** override `labels` per quiz or in the config.

## Assets

- Fonts are from Google Fonts via Fontsource, under the SIL Open Font License (licences in `public/fonts/`).
- The QuizBlitz logos are simple placeholders, and the background images and two music loops were made for
  this project and are free to use.
  Swap in your own branded assets by changing the theme JSON.
