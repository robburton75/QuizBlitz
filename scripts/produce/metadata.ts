/**
 * Publishing metadata for a rendered quiz: per-platform titles, captions, hashtags and (for regular YouTube
 * uploads) chapters. Pure functions; nothing is posted anywhere.
 *
 * Captions never give the answers away. The answer key is kept separately in metadata.json (for a pinned
 * comment or a reply, if wanted).
 */
import type { QuizVideo, Timeline } from '../../src/types';
import type { CaptionConfig, PlatformCaptionConfig } from './schedule';

export interface PlatformPost {
  platform: string;
  title?: string;
  caption: string;
  hashtags: string[];
  /** YouTube chapters ("0:00 Question 1" ...), already included in `caption`. */
  chapters?: string[];
}

export const PLATFORM_NAMES: Record<string, string> = {
  YOUTUBE_SHORTS: 'YouTube Shorts',
  YOUTUBE: 'YouTube',
  TIKTOK: 'TikTok',
  INSTAGRAM_REELS: 'Instagram Reels',
  FACEBOOK_REELS: 'Facebook Reels',
};

const tagify = (value: string) => value.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '');

/** Hashtags for a quiz on a platform: platform extras, then category tags, then the general ones, capped. */
export const hashtagsFor = (category: string, captions: CaptionConfig, platform: PlatformCaptionConfig = {}): string[] => {
  const all = [
    ...(platform.extraHashtags ?? []),
    ...(captions.categoryHashtags?.[category] ?? [tagify(`${category}quiz`)]),
    ...(captions.hashtags ?? []),
  ]
    .map(tagify)
    .filter(Boolean);
  const unique = [...new Set(all)];
  return platform.maxHashtags !== undefined ? unique.slice(0, platform.maxHashtags) : unique;
};

const clip = (text: string, max: number) => (text.length <= max ? text : `${text.slice(0, max - 1).trimEnd()}…`);

const mmss = (seconds: number) => {
  const s = Math.floor(seconds);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = String(s % 60).padStart(2, '0');
  return h ? `${h}:${String(m).padStart(2, '0')}:${sec}` : `${m}:${sec}`;
};

/**
 * YouTube chapters: one per question (question + answer), the first at 0:00 (the intro is folded into
 * Question 1 and the closing screen into the last question, because YouTube needs every chapter to be at
 * least 10 seconds). Returns [] if the timing would break YouTube's rules (3+ chapters, 10 s each).
 */
export const youtubeChapters = (timeline: Timeline, fps: number): string[] => {
  const starts = timeline.scenes
    .filter((s) => s.kind === 'question')
    .map((s, i) => ({ label: `Question ${(s.questionIndex ?? i) + 1}`, from: i === 0 ? 0 : s.from / fps }));
  if (starts.length < 3) return [];
  const end = timeline.durationInFrames / fps;
  for (let i = 0; i < starts.length; i++) {
    const next = i + 1 < starts.length ? starts[i + 1].from : end;
    if (next - starts[i].from < 10) return [];
  }
  return starts.map((c) => `${mmss(c.from)} ${c.label}`);
};

export interface PostInput {
  quiz: QuizVideo;
  platforms: string[];
  captions: CaptionConfig;
  timeline: Timeline;
  fps: number;
}

export const buildPosts = ({ quiz, platforms, captions, timeline, fps }: PostInput): PlatformPost[] =>
  platforms.map((platform) => {
    const pc = captions.platforms?.[platform] ?? {};
    const hashtags = hashtagsFor(quiz.category, captions, pc);
    const tagLine = hashtags.map((h) => `#${h}`).join(' ');
    const count = quiz.questions.length;
    const hook = quiz.intro.hook.trim();
    const sentence = (t?: string) => (t && t.trim() ? (/[.!?…]$/.test(t.trim()) ? t.trim() : `${t.trim()}.`) : undefined);
    const engage = [quiz.outro.closingSubMessage, quiz.outro.callToAction].map(sentence).filter(Boolean).join(' ');
    const isYouTube = platform === 'YOUTUBE' || platform === 'YOUTUBE_SHORTS';

    const title = isYouTube
      ? clip(`${hook} | ${count}-Question ${quiz.category} Quiz`.replace(/\s+/g, ' '), pc.titleMax ?? 100)
      : undefined;
    const chapters = platform === 'YOUTUBE' && pc.chapters !== false ? youtubeChapters(timeline, fps) : [];

    const lines = [
      hook,
      quiz.intro.subHook,
      `${count} ${quiz.category.toLowerCase()} questions, ${quiz.difficulty.toLowerCase()} difficulty. How many can you get?`,
      engage || undefined,
      chapters.length ? `\n${chapters.join('\n')}` : undefined,
      tagLine ? `\n${tagLine}` : undefined,
    ].filter((l): l is string => Boolean(l && l.trim()));

    return { platform, ...(title ? { title } : {}), caption: lines.join('\n'), hashtags, ...(chapters.length ? { chapters } : {}) };
  });

export const answerKey = (quiz: QuizVideo) =>
  quiz.questions.map((q, i) => ({ number: i + 1, question: q.question, answer: q.correctAnswer }));
