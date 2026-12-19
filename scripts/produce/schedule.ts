/**
 * Production schedule: turns config/production.config.json and a date range into posting slots.
 * Pure functions (no database), so they are unit tested in scripts/produce/test.ts.
 *
 * A slot is one video: a format (3, 5 or 10 questions), a date, a local posting time and an ordered list
 * of categories to try. The slot's name ("short3-20261221-1") never depends on the category, so running
 * the same week again finds the videos it already planned instead of planning new ones.
 */
import fs from 'node:fs';
import path from 'node:path';
import type { DeepPartial, VideoConfig } from '../../src/types';
import { PROJECT_ROOT } from '../lib/content';

export const DEFAULT_PRODUCTION_CONFIG = path.join(PROJECT_ROOT, 'config', 'production.config.json');

export const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'] as const;
export type Weekday = (typeof WEEKDAYS)[number];

export interface FormatConfig {
  label?: string;
  questions: number;
  /** ref.Platform codes, plus YOUTUBE for regular (non-Shorts) YouTube uploads. */
  platforms: string[];
  /** Local posting times (HH:MM in `timezone`). One video per time per posting day. */
  postTimes: string[];
  /** Posting days. Omitted = every day. */
  weekdays?: Weekday[];
  /** Category codes for this format. Omitted = the top-level list. */
  categories?: string[];
  /** Easy / Medium / Hard / Expert. Omitted = any (the planner prefers none). */
  difficulty?: string;
  /** true = only the requested difficulty; default false tops up from neighbouring difficulties. */
  strictDifficulty?: boolean;
  /** Theme code to use instead of each category's default theme. */
  theme?: string;
  /** Video config overrides for this format, e.g. { "video": { "width": 1920, "height": 1080 } } for widescreen. */
  configOverrides?: DeepPartial<VideoConfig>;
}

export interface PlatformCaptionConfig {
  maxHashtags?: number;
  extraHashtags?: string[];
  titleMax?: number;
  chapters?: boolean;
}

export interface CaptionConfig {
  hashtags?: string[];
  categoryHashtags?: Record<string, string[]>;
  platforms?: Record<string, PlatformCaptionConfig>;
}

export interface ProductionConfig {
  timezone: string;
  categories: string[];
  formats: Record<string, FormatConfig>;
  captions?: CaptionConfig;
}

export interface Slot {
  /** Stable name prefix: <format>-<yyyymmdd>-<n>. The planned video is <slotKey>-<category>. */
  slotKey: string;
  format: string;
  formatConfig: FormatConfig;
  /** yyyy-mm-dd (the video's ScheduledFor date, which cooldowns count from). */
  date: string;
  /** HH:MM local time in config.timezone. */
  time: string;
  /** Posting time as a UTC ISO string. */
  postAtUtc: string;
  /** Categories to try in order: the slot's turn in the rotation first, then the others. */
  categories: string[];
}

const TIME_RE = /^([01]\d|2[0-3]):[0-5]\d$/;
const FORMAT_RE = /^[a-z0-9]{1,20}$/;

export const loadProductionConfig = (file = DEFAULT_PRODUCTION_CONFIG): ProductionConfig => {
  const raw = JSON.parse(fs.readFileSync(file, 'utf8')) as ProductionConfig;
  return validateProductionConfig(raw, path.relative(process.cwd(), file) || file);
};

export const validateProductionConfig = (cfg: ProductionConfig, label = 'production config'): ProductionConfig => {
  const fail = (msg: string): never => {
    throw new Error(`${label}: ${msg}`);
  };
  if (!cfg || typeof cfg !== 'object') fail('must be a JSON object');
  if (typeof cfg.timezone !== 'string') fail('"timezone" must be an IANA time zone such as "Europe/London"');
  try {
    new Intl.DateTimeFormat('en-GB', { timeZone: cfg.timezone });
  } catch {
    fail(`unknown time zone "${cfg.timezone}"`);
  }
  if (!Array.isArray(cfg.categories) || cfg.categories.length === 0) fail('"categories" must list at least one category code');
  if (!cfg.formats || typeof cfg.formats !== 'object' || !Object.keys(cfg.formats).length) fail('"formats" must define at least one format');
  for (const [id, f] of Object.entries(cfg.formats)) {
    if (!FORMAT_RE.test(id)) fail(`format id "${id}" must be 1-20 lower-case letters or digits (it starts every video name)`);
    if (!Number.isInteger(f.questions) || f.questions < 1 || f.questions > 20) fail(`${id}.questions must be a whole number 1-20`);
    if (!Array.isArray(f.platforms) || !f.platforms.length) fail(`${id}.platforms must list at least one platform`);
    if (!Array.isArray(f.postTimes) || !f.postTimes.length) fail(`${id}.postTimes must list at least one HH:MM time`);
    for (const t of f.postTimes) if (!TIME_RE.test(t)) fail(`${id}.postTimes: "${t}" is not HH:MM`);
    if (new Set(f.postTimes).size !== f.postTimes.length) fail(`${id}.postTimes has a repeated time`);
    for (const d of f.weekdays ?? []) if (!WEEKDAYS.includes(d)) fail(`${id}.weekdays: "${d}" must be one of ${WEEKDAYS.join(', ')}`);
    if (f.categories !== undefined && (!Array.isArray(f.categories) || !f.categories.length)) {
      fail(`${id}.categories must list at least one category code, or be left out`);
    }
  }
  return cfg;
};

/** yyyy-mm-dd + n days. Dates are handled as UTC calendar dates, so no daylight-saving surprises. */
export const addDays = (date: string, n: number): string => {
  const d = new Date(`${date}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
};

const dayNumber = (date: string) => Math.round(Date.parse(`${date}T00:00:00Z`) / 86_400_000);
export const weekdayOf = (date: string): Weekday => WEEKDAYS[new Date(`${date}T00:00:00Z`).getUTCDay()];

/** Offset (minutes) of `timeZone` from UTC at a given instant. */
const zoneOffsetMinutes = (instant: number, timeZone: string): number => {
  const parts = Object.fromEntries(
    new Intl.DateTimeFormat('en-GB', {
      timeZone,
      hourCycle: 'h23',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    })
      .formatToParts(new Date(instant))
      .map((p) => [p.type, p.value]),
  );
  const asUtc = Date.UTC(+parts.year, +parts.month - 1, +parts.day, +parts.hour, +parts.minute, +parts.second);
  return Math.round((asUtc - instant) / 60_000);
};

/** Local wall-clock date + time in `timeZone` -> UTC ISO string (handles daylight saving). */
export const localToUtc = (date: string, time: string, timeZone: string): string => {
  const wall = Date.parse(`${date}T${time}:00Z`);
  let guess = wall - zoneOffsetMinutes(wall, timeZone) * 60_000;
  guess = wall - zoneOffsetMinutes(guess, timeZone) * 60_000; // second pass settles DST changeover days
  return new Date(guess).toISOString().replace('.000Z', 'Z');
};

/**
 * Category order for one slot. Every posting slot across all formats takes the next turn in a fixed
 * rotation that is counted from the calendar, not from the run, so a slot always gets the same first
 * choice however the date range is cut. The rest of the list follows as fallbacks (used when a category
 * has run out of questions that are out of cooldown).
 */
export const categoryOrder = (categories: string[], turn: number): string[] => {
  const n = categories.length;
  const start = ((turn % n) + n) % n;
  return [...categories.slice(start), ...categories.slice(0, start)];
};

export interface BuildSlotsOptions {
  start: string;
  days: number;
  /** Only these format ids. */
  formats?: string[];
}

export const buildSlots = (cfg: ProductionConfig, options: BuildSlotsOptions): Slot[] => {
  const formatIds = options.formats ?? Object.keys(cfg.formats);
  for (const id of formatIds) if (!cfg.formats[id]) throw new Error(`Unknown format "${id}" (known: ${Object.keys(cfg.formats).join(', ')})`);

  const slots: Slot[] = [];
  for (let d = 0; d < options.days; d++) {
    const date = addDays(options.start, d);
    const day = dayNumber(date);
    const daySlots: Slot[] = [];
    for (const format of formatIds) {
      const f = cfg.formats[format];
      if (f.weekdays?.length && !f.weekdays.includes(weekdayOf(date))) continue;
      const list = f.categories ?? cfg.categories;
      // Formats are offset from each other so the 3- and 5-question videos of a day start on different categories.
      const formatOffset = Object.keys(cfg.formats).indexOf(format) * 3;
      [...f.postTimes].sort().forEach((time, i) => {
        const turn = day * f.postTimes.length + i + formatOffset;
        daySlots.push({
          slotKey: `${format}-${date.replace(/-/g, '')}-${i + 1}`,
          format,
          formatConfig: f,
          date,
          time,
          postAtUtc: localToUtc(date, time, cfg.timezone),
          categories: categoryOrder(list, turn),
        });
      });
    }
    // In posting order, a category that is already the first choice of an earlier slot that day moves to the
    // back, so one day's videos cover different categories wherever the lists allow.
    daySlots.sort((a, b) => a.postAtUtc.localeCompare(b.postAtUtc) || a.slotKey.localeCompare(b.slotKey));
    const used = new Set<string>();
    for (const slot of daySlots) {
      slot.categories = [...slot.categories.filter((c) => !used.has(c)), ...slot.categories.filter((c) => used.has(c))];
      used.add(slot.categories[0]);
      slots.push(slot);
    }
  }
  return slots.sort((a, b) => a.postAtUtc.localeCompare(b.postAtUtc) || a.slotKey.localeCompare(b.slotKey));
};

/** Video name for a slot: <slotKey>-<category>, e.g. short3-20261221-1-geography (with -r2, -r3 ... after a replan). */
export const videoName = (slotKey: string, categoryCode: string, attempt = 1): string =>
  `${slotKey}-${categoryCode.toLowerCase().replace(/[^a-z0-9]+/g, '')}${attempt > 1 ? `-r${attempt}` : ''}`;
