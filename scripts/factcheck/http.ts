/**
 * Polite, resilient HTTP for the reference sources:
 *  - a rate limit per source (MusicBrainz allows 1 request a second, for example),
 *  - retries with back-off on timeouts, 429 and 5xx (honouring Retry-After),
 *  - a circuit breaker: after N failures in a row a source is treated as down for the rest of the run,
 *    so an outage costs seconds, not hours,
 *  - a disk cache (out/factcheck-cache), so a re-run or a build shortly after a bank check costs nothing.
 * A source that is down raises SourceUnavailable; the checker records SourceError and tries again next time.
 */
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import type { FactCheckConfig } from './config';
import { SourceUnavailable } from './types';

export interface GetOptions {
  headers?: Record<string, string>;
  /** Shorter cache life for answers that change over time. */
  timeSensitive?: boolean;
  /** Text that identifies the request in the cache when the URL holds a secret (an API key). */
  cacheKey?: string;
  /** 404 means "no such thing", not an outage: return null. */
  notFoundIsNull?: boolean;
  /** Optional minimum pause on HTTP 429, in addition to respecting Retry-After. */
  min429WaitMs?: number;
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

class Limiter {
  private next = 0;
  constructor(private readonly perSecond: number) {}
  async wait() {
    const gap = 1000 / Math.max(0.1, this.perSecond);
    const now = Date.now();
    const at = Math.max(now, this.next);
    this.next = at + gap;
    if (at > now) await sleep(at - now);
  }
}

export class SourceClient {
  private readonly limiter: Limiter;
  private failuresInARow = 0;
  private down = false;
  stats = { requests: 0, cacheHits: 0, failures: 0 };

  constructor(
    readonly name: string,
    private readonly cfg: FactCheckConfig,
    requestsPerSecond: number,
    private readonly fetchImpl: typeof fetch = globalThis.fetch,
  ) {
    this.limiter = new Limiter(requestsPerSecond);
  }

  get isDown() {
    return this.down;
  }

  private cacheFile(id: string) {
    const hash = crypto.createHash('sha256').update(id).digest('hex').slice(0, 32);
    return path.join(this.cfg.cacheDir, this.name.toLowerCase().replace(/[^a-z0-9]+/g, '-'), `${hash}.json`);
  }

  private readCache(file: string, timeSensitive: boolean): unknown | undefined {
    try {
      const stat = fs.statSync(file);
      const maxAgeMs = timeSensitive ? this.cfg.timeSensitiveCacheHours * 3_600_000 : this.cfg.cacheDays * 86_400_000;
      if (Date.now() - stat.mtimeMs > maxAgeMs) return undefined;
      return JSON.parse(fs.readFileSync(file, 'utf8')).body;
    } catch {
      return undefined;
    }
  }

  private writeCache(file: string, id: string, body: unknown) {
    try {
      fs.mkdirSync(path.dirname(file), { recursive: true });
      fs.writeFileSync(file, JSON.stringify({ request: id, savedAt: new Date().toISOString(), body }));
    } catch {
      /* a cache that cannot be written only costs speed */
    }
  }

  /** GET a JSON document. Returns null for a 404 when notFoundIsNull is set. */
  async getJson<T = unknown>(url: string, opts: GetOptions = {}): Promise<T | null> {
    const id = opts.cacheKey ?? url;
    const file = this.cacheFile(id);
    const cached = this.readCache(file, !!opts.timeSensitive);
    if (cached !== undefined) {
      this.stats.cacheHits++;
      return cached as T | null;
    }
    if (this.cfg.offline) throw new SourceUnavailable(this.name, 'offline mode (FACTCHECK_OFFLINE)');
    if (this.down) throw new SourceUnavailable(this.name, 'skipped: the source failed repeatedly earlier in this run');

    let lastError = '';
    let fatal = false;
    for (let attempt = 0; attempt <= this.cfg.retries; attempt++) {
      await this.limiter.wait();
      this.stats.requests++;
      let retryAfterMs = 0;
      try {
        const res = await this.fetchImpl(url, {
          headers: { 'User-Agent': this.cfg.userAgent, Accept: 'application/json', ...opts.headers },
          signal: AbortSignal.timeout(this.cfg.requestTimeoutMs),
        });
        if (res.ok) {
          const body = (await res.json()) as T;
          this.failuresInARow = 0;
          this.writeCache(file, id, body);
          return body;
        }
        if (res.status === 404 && opts.notFoundIsNull) {
          this.failuresInARow = 0;
          this.writeCache(file, id, null);
          return null;
        }
        lastError = `HTTP ${res.status}`;
        if (res.status === 401 || res.status === 403) {
          // A bad key or a block will not fix itself by retrying.
          lastError += ' (check the API key or the network policy)';
          fatal = true;
          break;
        }
        if (res.status !== 429 && res.status < 500) break;
        const header = res.headers.get('retry-after');
        const seconds = Number(header);
        if (Number.isFinite(seconds) && seconds > 0) retryAfterMs = Math.min(seconds * 1000, 60_000);
        if (res.status === 429 && opts.min429WaitMs) {
          const delay = Number.isFinite(seconds) ? seconds * 1000 : Date.parse(header!) - Date.now();
          if (delay > 60_000) {
            lastError += ' (Retry-After: ' + header + '). Try again later.';
            break;
          }
          retryAfterMs = Math.max(opts.min429WaitMs, delay || 0);
        }
      } catch (err) {
        lastError = (err as Error).name === 'TimeoutError' ? 'timed out' : (err as Error).message;
      }
      if (attempt < this.cfg.retries) await sleep(Math.max(retryAfterMs, 500 * 2 ** attempt));
    }
    this.stats.failures++;
    this.failuresInARow++;
    if (fatal || this.failuresInARow >= this.cfg.circuitBreakerFailures) this.trip(lastError);
    throw new SourceUnavailable(this.name, lastError || 'request failed');
  }

  private trip(reason: string) {
    if (!this.down) console.warn(`  ! ${this.name} is unavailable (${reason}); its questions are marked SourceError for this run.`);
    this.down = true;
    throw new SourceUnavailable(this.name, reason);
  }
}
