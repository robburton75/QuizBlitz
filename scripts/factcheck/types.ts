/** Shared types for the fact checker. */

export type FactStatus =
  | 'Verified'
  | 'Disputed'
  | 'Unconfirmed'
  | 'NotFound'
  | 'Unsupported'
  | 'ManualCheck'
  | 'SourceError';

/** A question as the checker sees it. */
export interface CheckInput {
  id?: number | string;
  question: string;
  answer: string;
  /** Wrong options to check too (a wrong option that is also right is a problem). */
  wrongOptions?: string[];
  category?: string;
  subCategory?: string;
  /** Set by hand in the database; overrides the automatic detection. */
  timeSensitiveOverride?: boolean | null;
}

/** One accepted answer from a source, with other spellings. */
export interface SourceValue {
  label: string;
  aliases?: string[];
}

/** What a source lookup found. */
export interface Lookup {
  /** Accepted answers; empty when the subject was found but has no value for this fact. */
  values: SourceValue[];
  /** The subject was not found at all. */
  notFound?: boolean;
  url?: string;
  /** What was matched, e.g. "Kuwait (Q817)". */
  subject?: string;
  note?: string;
  /**
   * Other items with the same name (a painting and a song both called "The Kiss"), best known first. The answer may
   * be about one of them. weight: how well known it is next to the main item (sitelinks, 1 = as well known).
   */
  alternatives?: Array<{ values: SourceValue[]; url?: string; subject?: string; weight: number }>;
}

/** A fact a question asserts, recognised from its wording. */
export interface Claim {
  /** e.g. wikidata:capital */
  checker: string;
  /** Human-readable source name, e.g. Wikidata. */
  source: string;
  /** Runs the lookup. Throws SourceUnavailable when the source is down. */
  lookup: () => Promise<Lookup>;
  /** How answers are compared: strict (names of places, symbols) or loose (people, teams: "Rowling" = "J. K. Rowling"). */
  match: 'strict' | 'loose' | 'number' | 'year';
  /**
   * What a mismatch means. Disputed: the source is authoritative and complete for this fact (a capital, a chemical
   * symbol). Unconfirmed: the source may be incomplete (songs have covers, countries have several languages).
   */
  onMismatch: 'Disputed' | 'Unconfirmed';
  /** Only one answer can be right, so a wrong option that matches the source is also a problem. */
  exclusive: boolean;
  /** The answer can change over time. */
  timeSensitive?: boolean;
}

export interface CheckResult {
  status: FactStatus;
  checker: string;
  source: string;
  sourceUrl?: string;
  /** What the source gives as the answer. */
  sourceSays?: string;
  detail?: string;
  timeSensitive: boolean;
  /** Wrong options that the source says are also right. */
  conflictingOptions?: string[];
}

export class SourceUnavailable extends Error {
  constructor(
    public readonly sourceName: string,
    message: string,
  ) {
    super(`${sourceName}: ${message}`);
  }
}
