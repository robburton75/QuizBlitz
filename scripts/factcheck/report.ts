/** CSV report of a fact-check run. */
import fs from 'node:fs';
import path from 'node:path';
import type { CheckOutcome } from './engine';

const cell = (v: unknown) => {
  const s = v === undefined || v === null ? '' : String(v);
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

export interface ReportRow {
  id: string | number;
  question: string;
  answer: string;
  category?: string;
  outcome: CheckOutcome;
  note?: string;
  videoId?: string;
  importSourceUrl?: string;
}

export const writeReport = (file: string, rows: ReportRow[], youtube = false) => {
  const header = ['id', 'status', 'question', 'answer', 'source_says', 'source', 'checker', 'detail', 'time_sensitive', 'source_url', 'category', 'note'];
  if (youtube) header.push('video_id', 'import_source_url');
  const lines = rows.map((r) =>
    [r.id, r.outcome.status, r.question, r.answer, r.outcome.sourceSays, r.outcome.source, r.outcome.checker, r.outcome.detail,
      r.outcome.timeSensitive ? 'yes' : '', r.outcome.sourceUrl, r.category, r.note,
      ...(youtube ? [r.videoId, r.importSourceUrl] : [])].map(cell).join(','),
  );
  fs.mkdirSync(path.dirname(path.resolve(file)), { recursive: true });
  fs.writeFileSync(file, `﻿${[header.join(','), ...lines].join('\r\n')}\r\n`);
};

export const tally = (outcomes: CheckOutcome[]) => {
  const counts = new Map<string, number>();
  for (const o of outcomes) counts.set(o.status, (counts.get(o.status) ?? 0) + 1);
  const order = ['Verified', 'Disputed', 'Unconfirmed', 'NotFound', 'Unsupported', 'ManualCheck', 'SourceError'];
  return order.filter((k) => counts.has(k)).map((k) => `${k} ${counts.get(k)}`).join(', ');
};
