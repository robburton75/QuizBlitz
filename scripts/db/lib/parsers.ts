/**
 * Question file parsers. Each parser turns a file into ParsedQuestion rows; the database does all
 * validation, normalisation and duplicate detection (ingest.usp_IngestFile), so parsers stay simple
 * and only need to report what is in the file and where.
 */
import path from 'node:path';

export interface ParsedQuestion {
  /** 1-based position in the file. */
  row: number;
  /** Line number where the question starts (text files). */
  line?: number;
  category?: string;
  difficulty?: string;
  question?: string;
  options: string[];
  correctAnswer?: string;
  explanation?: string;
  funFact?: string;
}

export interface ParseResult {
  parser: string;
  version: string;
  questions: ParsedQuestion[];
  /** Problems the parser could not attach to a question (e.g. stray lines). */
  warnings: string[];
}

export type Parser = (text: string, fileName: string) => ParseResult;

const isObject = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const asString = (v: unknown) => (typeof v === 'string' ? v : v === undefined || v === null ? undefined : String(v));

const fromObject = (q: Record<string, unknown>, row: number, category?: string, difficulty?: string): ParsedQuestion => ({
  row,
  category: asString(q.category) ?? category,
  difficulty: asString(q.difficulty) ?? difficulty,
  question: asString(q.question),
  options: Array.isArray(q.options) ? q.options.map((o) => asString(o) ?? '') : [],
  correctAnswer: asString(q.correctAnswer),
  explanation: asString(q.explanation),
  funFact: asString(q.funFact),
});

/**
 * JSON sources already used by the project:
 *  - a quiz file (data/*.json):          { category, difficulty, questions: [...] }
 *  - the sample question bank:           { geography: { category, questions: [...] }, ... }
 *  - a plain array of questions, each with its own category / difficulty.
 */
export const parseJson: Parser = (text) => {
  const data: unknown = JSON.parse(text.replace(/^﻿/, ''));
  const questions: ParsedQuestion[] = [];
  const add = (list: unknown, category?: string, difficulty?: string) => {
    if (!Array.isArray(list)) return;
    for (const q of list) if (isObject(q)) questions.push(fromObject(q, questions.length + 1, category, difficulty));
  };

  if (Array.isArray(data)) add(data);
  else if (isObject(data) && Array.isArray(data.questions)) add(data.questions, asString(data.category), asString(data.difficulty));
  else if (isObject(data)) {
    for (const group of Object.values(data)) {
      if (isObject(group)) add(group.questions, asString(group.category), asString(group.difficulty));
    }
  }
  return { parser: 'json', version: '1', questions, warnings: questions.length ? [] : ['No questions found in the JSON.'] };
};

/**
 * Plain-text question files. The exact layout is not known yet: this is replaced once a sample file
 * has been seen. Until then .txt files are refused with a clear message rather than guessed at.
 */
export const parseTxt: Parser = () => {
  throw new Error('The .txt parser has not been written yet: it is waiting for a sample question file.');
};

export const pickParser = (file: string, format?: string): Parser => {
  const kind = (format ?? path.extname(file).slice(1)).toLowerCase();
  if (kind === 'json') return parseJson;
  if (kind === 'txt' || kind === 'text') return parseTxt;
  throw new Error(`Don't know how to read "${path.basename(file)}". Use --format txt or --format json.`);
};
