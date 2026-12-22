export function source(kind: string, raw: string) {
  const u = new URL(raw);
  const path = u.pathname.replace(/\/$/, '');
  const root = 'https://www.youtube.com';
  if (u.protocol !== 'https:' || u.username || u.password || u.port) throw Error('Use an HTTPS YouTube URL');
  if (['youtube.com', 'www.youtube.com', 'm.youtube.com'].includes(u.hostname)) {
    if (
      kind === 'channel' &&
      /^\/(?:@[\p{L}\p{N}_.-]+|(?:channel|c|user)\/[\w.-]+)(?:\/videos)?$/u.test(decodeURIComponent(path))
    )
      return root + path.replace(/\/videos$/, '') + '/videos';
    const list = u.searchParams.get('list') || '';
    if (kind === 'playlist' && /^[\w-]+$/.test(list)) return root + '/playlist?list=' + list;
    if (kind === 'video' && path === '/watch') return videoId(u.searchParams.get('v') || '');
  }
  if (kind === 'video' && u.hostname === 'youtu.be') return videoId(path.slice(1));
  throw Error('Invalid YouTube ' + kind + ' URL');
}
export function videoId(s: string) {
  if (!/^[\w-]{11}$/.test(s)) throw Error('Invalid video ID');
  return s;
}
export interface Entry {
  id: string;
  title: string;
  seconds?: number | null;
  live?: string;
}
export function select(rows: Entry[], include = '', exclude = '', min = 0, max = 0) {
  const matches = (s: string, k: string) =>
    k.split(',').some((x) => x.trim() && s.toLowerCase().includes(x.trim().toLowerCase()));
  return rows.filter(
    (r) =>
      /^[\w-]{11}$/.test(r.id) &&
      !['is_live', 'is_upcoming'].includes(r.live || '') &&
      (!include || matches(r.title, include)) &&
      !matches(r.title, exclude) &&
      (!min || (r.seconds ?? -1) >= min * 60) &&
      (!max || (r.seconds ?? Infinity) <= max * 60),
  );
}
export function outcome(s: string, attempt: number) {
  if (s === 'Deferred' && attempt >= 3) return 'Failed';
  return s;
}
// mssql 12.8 accepts per-request options for pools and transactions.
// Keep the longer wait local to SQL imports, including their dry runs.
export function importRequest<T>(owner: { request(options: { requestTimeout: number }): T }): T {
  return owner.request({ requestTimeout: 300_000 });
}

export function review(rows: unknown) {
  if (!Array.isArray(rows) || !rows.length) throw Error('Expected a non-empty JSON array');
  for (const r of rows) {
    if (
      !r ||
      !['question', 'answer', 'category', 'difficulty', 'source'].every(
        (k) => typeof r[k] === 'string' && r[k].trim(),
      ) ||
      !/^https?:\/\//.test(r.source) ||
      !new URL(r.source).hostname ||
      r.verified !== true
    )
      throw Error('Each question needs a reviewed answer, category, difficulty, source URL and verified=true');
  }
  return rows.map(({ question, answer, category, difficulty, source }) => ({
    question,
    answer,
    category,
    difficulty,
    source,
    verified: true,
  }));
}

export function batchId(value: string) {
  if (!/^[\da-f]{8}-(?:[\da-f]{4}-){3}[\da-f]{12}$/i.test(value)) throw Error('Expected batch UUID');
  return value;
}

export function takeNew(items: Entry[], known: string[], limit: number) {
  const seen = new Set(known);
  const selected: Entry[] = [];
  for (const item of items) {
    if (seen.has(item.id)) continue;
    seen.add(item.id);
    selected.push(item);
    if (selected.length === limit) break;
  }
  return selected;
}

export function pendingFiles(episodes: { VideoId: string; Analysis: string }[], files: string[]) {
  if (!episodes.length) throw Error('Unknown YouTube export batch');
  const names = new Set(files);
  return episodes
    .filter((row) => row.Analysis !== 'Analysed')
    .map((row) => {
      const id = videoId(row.VideoId);
      if (row.Analysis !== 'Analysing') throw Error('Unexpected analysis status for ' + id);
      const name = id + '.json';
      if (!names.has(name)) throw Error('Missing reviewed file youtube-imports/' + name + ' (case sensitive)');
      return { id, path: 'youtube-imports/' + name };
    });
}
