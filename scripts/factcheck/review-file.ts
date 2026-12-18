import { createHash } from 'node:crypto';
import fs from 'node:fs';

export const hash = (text: string) => createHash('sha256').update(text).digest('hex');

// Position numbers are specific to one ordered export. Normalise Windows line endings.
export function decisions(file: string, count: number, digest: string) {
  const text = fs.readFileSync('scripts/factcheck/' + file, 'utf8')
    .trim().replace(/\r\n/g, '\n').split('\n').slice(1);
  if (text.length !== count || hash(text.join('\n')) !== digest)
    throw new Error('Review decisions have changed. Restore the reviewed ' + file + '.');
  return text.map((line, i) => {
    const [position, recommendation, detail] = line.split('\t');
    if (+position !== i + 1 || !detail || !['Hold', 'Approve'].includes(recommendation))
      throw new Error('Invalid review decision at position ' + (i + 1));
    return recommendation === 'Approve'
      ? { recommendation, links: detail.split(' '), reason: undefined }
      : { recommendation, links: [], reason: detail };
  });
}
