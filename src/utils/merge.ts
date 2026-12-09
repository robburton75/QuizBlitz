import type { DeepPartial } from '../types';

const isPlainObject = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value);

/**
 * Deep-merges `override` into `base` without mutating either.
 * Arrays and primitives in the override replace the base value entirely.
 * `undefined` values in the override are ignored.
 */
export const deepMerge = <T>(base: T, override: DeepPartial<T> | undefined | null): T => {
  if (!override) {
    return base;
  }
  if (!isPlainObject(base) || !isPlainObject(override)) {
    return override as T;
  }
  const result: Record<string, unknown> = { ...base };
  for (const [key, value] of Object.entries(override)) {
    if (value === undefined) {
      continue;
    }
    const current = result[key];
    result[key] = isPlainObject(current) && isPlainObject(value) ? deepMerge(current, value) : value;
  }
  return result as T;
};
