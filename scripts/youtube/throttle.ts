/** The existing control row is the single source of truth. Never loosen custom settings. */
export const cautious = {
  GapSeconds: 180,
  HourCap: 10,
  DayCap: 40,
  BatchSize: 5,
  RestMinutes: 30,
};
export const blockSeconds = 24 * 60 * 60;
export type Limits = typeof cautious;

export function tighten(current: Limits): Limits {
  return {
    GapSeconds: Math.max(current.GapSeconds, cautious.GapSeconds),
    HourCap: Math.min(current.HourCap, cautious.HourCap),
    DayCap: Math.min(current.DayCap, cautious.DayCap),
    BatchSize: Math.min(current.BatchSize, cautious.BatchSize),
    RestMinutes: Math.max(current.RestMinutes, cautious.RestMinutes),
  };
}

export function blockDelay(current: Limits, retryAfter: number) {
  const target = tighten(current);
  const enabled = (Object.keys(target) as (keyof Limits)[]).every((key) => current[key] === target[key]);
  return Math.max(enabled ? blockSeconds : 0, retryAfter);
}
