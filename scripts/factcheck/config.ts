/**
 * Fact-check settings: config/factcheck.config.json, plus API keys from the environment or database/db.env
 * (git-ignored). Keys are never read from the committed config file.
 */
import fs from 'node:fs';
import path from 'node:path';
import { PROJECT_ROOT } from '../lib/content';
import { loadEnvFile } from '../db/lib/db';

export interface SourceSettings {
  enabled: boolean;
  requestsPerSecond: number;
  [key: string]: unknown;
}

export interface BuildSettings {
  mode: 'enforce' | 'warn' | 'off';
  onFail: 'swap' | 'skip' | 'fail';
  maxSwapsPerQuestion: number;
  block: string[];
  timeSensitiveRequireVerified: boolean;
  onSourceError: 'use-last-result' | 'allow' | 'swap';
  staleAfterDays: number;
  checkWrongOptions: boolean;
}

export interface FactCheckConfig {
  userAgent: string;
  cacheDir: string;
  cacheDays: number;
  timeSensitiveCacheHours: number;
  requestTimeoutMs: number;
  retries: number;
  circuitBreakerFailures: number;
  concurrency: number;
  sources: Record<'wikidata' | 'musicbrainz' | 'tmdb' | 'omdb' | 'restcountries' | 'jolpica', SourceSettings>;
  manualCheckPatterns: string[];
  manualCheckSubCategories: string[];
  timeSensitivePatterns: string[];
  build: BuildSettings;
  /** From the environment, not the file. */
  keys: { tmdb?: string; omdb?: string; restcountries?: string };
  /** FACTCHECK_OFFLINE=1: only local checks run; every web source reports SourceError. */
  offline: boolean;
}

export const DEFAULT_CONFIG_FILE = path.join(PROJECT_ROOT, 'config', 'factcheck.config.json');

const stripComments = (o: unknown): unknown => {
  if (Array.isArray(o)) return o.map(stripComments);
  if (o && typeof o === 'object')
    return Object.fromEntries(
      Object.entries(o as Record<string, unknown>)
        .filter(([k]) => !k.startsWith('$'))
        .map(([k, v]) => [k, stripComments(v)]),
    );
  return o;
};

export const loadFactCheckConfig = (file = process.env.FACTCHECK_CONFIG || DEFAULT_CONFIG_FILE): FactCheckConfig => {
  loadEnvFile();
  const raw = stripComments(JSON.parse(fs.readFileSync(file, 'utf8'))) as Omit<FactCheckConfig, 'keys' | 'offline'>;
  const env = process.env;
  return {
    ...raw,
    cacheDir: path.resolve(PROJECT_ROOT, env.FACTCHECK_CACHE_DIR || raw.cacheDir),
    keys: {
      tmdb: env.TMDB_API_KEY || env.TMDB_READ_TOKEN || undefined,
      omdb: env.OMDB_API_KEY || undefined,
      restcountries: env.RESTCOUNTRIES_API_KEY || undefined,
    },
    offline: /^(1|true|yes)$/i.test(env.FACTCHECK_OFFLINE ?? ''),
  };
};
