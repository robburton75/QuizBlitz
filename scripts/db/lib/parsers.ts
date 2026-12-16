/**
 * Question file parsers. Each parser turns a file into ParsedQuestion rows; the database does all
 * validation, normalisation and duplicate detection (ingest.usp_IngestFile), so parsers only report
 * what is in the file and where.
 *
 * Supported:
 *  - Delimited files (.csv, .tsv, or .txt that holds a table): comma, semicolon, tab or pipe separated, with a
 *    header row. Column names are matched loosely (see COLUMN_ALIASES), so files that call the same thing by
 *    different names, add columns, or leave some out all work. Unknown columns are reported and ignored.
 *  - JSON: a quiz file, the sample question bank, or an array of questions.
 */
import path from 'node:path';

export interface ParsedQuestion {
  /** 1-based position in the file. */
  row: number;
  /** Line number where the question starts. */
  line?: number;
  /** The file's own id for the row, if it has one. */
  sourceRef?: string;
  category?: string;
  subCategory?: string;
  difficulty?: string;
  questionType?: string;
  isTrap?: boolean;
  question?: string;
  /** Answer options; may be empty when the file only gives the correct answer. */
  options: string[];
  correctAnswer?: string;
  explanation?: string;
  funFact?: string;
}

export interface ParseResult {
  parser: string;
  version: string;
  questions: ParsedQuestion[];
  /** Problems that don't belong to one question (unknown columns, stray lines ...). */
  warnings: string[];
}

export type Parser = (text: string, fileName: string) => ParseResult;

/* ------------------------------------------------------------------------------------------------ */
/* Text decoding                                                                                     */
/* ------------------------------------------------------------------------------------------------ */

/** UTF-8 (with or without BOM), UTF-16 with BOM, or Windows-1252 (Excel's "CSV" on Windows) as a fallback. */
export const decodeText = (bytes: Buffer): { text: string; encoding: string } => {
  if (bytes[0] === 0xff && bytes[1] === 0xfe) return { text: new TextDecoder('utf-16le').decode(bytes.subarray(2)), encoding: 'utf-16le' };
  if (bytes[0] === 0xfe && bytes[1] === 0xff) return { text: new TextDecoder('utf-16be').decode(bytes.subarray(2)), encoding: 'utf-16be' };
  try {
    const text = new TextDecoder('utf-8', { fatal: true }).decode(bytes);
    return { text: text.replace(/^﻿/, ''), encoding: 'utf-8' };
  } catch {
    return { text: new TextDecoder('windows-1252').decode(bytes), encoding: 'windows-1252' };
  }
};

/* ------------------------------------------------------------------------------------------------ */
/* Delimited (CSV-style) files                                                                       */
/* ------------------------------------------------------------------------------------------------ */

type Field =
  | 'sourceRef' | 'question' | 'correctAnswer' | 'options' | 'option' | 'wrong' | 'category' | 'subCategory'
  | 'difficulty' | 'questionType' | 'isTrap' | 'explanation' | 'funFact';

/** Header names (lower-case, spaces/dashes/underscores removed) for each field. */
const COLUMN_ALIASES: Record<Field, string[]> = {
  sourceRef: ['id', 'questionid', 'qid', 'ref', 'reference', 'no', 'number', 'num'],
  question: ['question', 'questiontext', 'q', 'text', 'prompt'],
  correctAnswer: ['answer', 'correctanswer', 'correct', 'rightanswer', 'solution', 'a'],
  options: ['options', 'choices', 'answers', 'alloptions'],
  option: [], // option1..4, optiona..d, choice1.., (matched by pattern below)
  wrong: [], // wronganswer1.., incorrect1.., distractor1.. (matched by pattern below)
  category: ['category', 'cat', 'topic', 'subject'],
  subCategory: ['subcategory', 'subcat', 'subtopic', 'section'],
  difficulty: ['difficulty', 'level', 'diff', 'difficultylevel'],
  questionType: ['questiontype', 'type', 'format', 'style'],
  isTrap: ['istrap', 'trap', 'trick', 'istrick', 'trickquestion'],
  explanation: ['explanation', 'explain', 'reason', 'why', 'answerexplanation'],
  funFact: ['funfact', 'fact', 'trivia', 'didyouknow'],
};

const headerKey = (h: string) => h.trim().toLowerCase().replace(/[\s_\-.()]/g, '');

const classifyHeader = (h: string): Field | null => {
  const k = headerKey(h);
  if (/^(option|choice|opt)[1-4a-d]$/.test(k)) return 'option';
  if (/^(wrong|incorrect|wronganswer|incorrectanswer|distractor|false|falseanswer)[1-9]?$/.test(k)) return 'wrong';
  for (const [field, names] of Object.entries(COLUMN_ALIASES) as [Field, string[]][]) if (names.includes(k)) return field;
  return null;
};

/** Picks the delimiter that splits the header line into the most recognised columns. */
const detectDelimiter = (headerLine: string): string => {
  const candidates = [',', ';', '\t', '|'];
  let best = ',';
  let bestScore = -1;
  for (const d of candidates) {
    const cells = splitCsvLine(headerLine, d);
    const score = cells.filter((c) => classifyHeader(c)).length * 10 + cells.length;
    if (cells.length > 1 && score > bestScore) {
      best = d;
      bestScore = score;
    }
  }
  return best;
};

const splitCsvLine = (line: string, d: string) => parseCsv(line, d)[0]?.cells ?? [];

/** RFC 4180 CSV: quoted fields, doubled quotes, delimiters and line breaks inside quotes. */
export const parseCsv = (text: string, d: string): Array<{ line: number; cells: string[] }> => {
  const rows: Array<{ line: number; cells: string[] }> = [];
  let cells: string[] = [];
  let cell = '';
  let quoted = false;
  let line = 1;
  let rowStart = 1;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"') {
        if (text[i + 1] === '"') {
          cell += '"';
          i++;
        } else quoted = false;
      } else {
        if (ch === '\n') line++;
        cell += ch;
      }
      continue;
    }
    if (ch === '"' && cell.trim() === '') {
      quoted = true;
      cell = '';
    } else if (ch === d) {
      cells.push(cell);
      cell = '';
    } else if (ch === '\n' || ch === '\r') {
      if (ch === '\r' && text[i + 1] === '\n') i++;
      cells.push(cell);
      rows.push({ line: rowStart, cells });
      cells = [];
      cell = '';
      line++;
      rowStart = line;
    } else cell += ch;
  }
  if (cell !== '' || cells.length) {
    cells.push(cell);
    rows.push({ line: rowStart, cells });
  }
  return rows;
};

const truthy = (v: string) => /^(true|yes|y|1|t|x)$/i.test(v.trim());

/** Splits an "options" cell: "A | B | C", "A; B; C" or a JSON array. */
const splitOptions = (v: string): string[] => {
  const t = v.trim();
  if (!t) return [];
  if (t.startsWith('[')) {
    try {
      const arr = JSON.parse(t);
      if (Array.isArray(arr)) return arr.map(String);
    } catch {
      /* fall through */
    }
  }
  const sep = t.includes('|') ? '|' : t.includes(';') ? ';' : null;
  return sep ? t.split(sep).map((s) => s.trim()).filter(Boolean) : [t];
};

/** True when the text looks like a delimited table with a recognisable header row. */
export const looksDelimited = (text: string): boolean => {
  const first = text.split(/\r?\n/).find((l) => l.trim() !== '') ?? '';
  const d = detectDelimiter(first);
  const fields = splitCsvLine(first, d).map(classifyHeader);
  return fields.includes('question') && (fields.includes('correctAnswer') || fields.includes('option'));
};

export const parseDelimited: Parser = (text) => {
  const warnings: string[] = [];
  const firstLine = text.split(/\r?\n/).find((l) => l.trim() !== '') ?? '';
  const delimiter = detectDelimiter(firstLine);
  const rows = parseCsv(text, delimiter).filter((r) => r.cells.some((c) => c.trim() !== ''));
  if (rows.length === 0) return { parser: 'delimited', version: '1', questions: [], warnings: ['The file is empty.'] };

  const header = rows[0].cells;
  const fields = header.map(classifyHeader);
  const unknown = header.filter((h, i) => !fields[i] && h.trim() !== '');
  if (unknown.length) warnings.push(`Ignored column(s): ${unknown.join(', ')}`);
  if (!fields.includes('question')) throw new Error(`No question column found. Columns: ${header.join(', ')}`);
  if (!fields.includes('correctAnswer') && !fields.includes('option'))
    throw new Error(`No answer column found. Columns: ${header.join(', ')}`);

  const questions: ParsedQuestion[] = [];
  for (const r of rows.slice(1)) {
    const q: ParsedQuestion = { row: questions.length + 1, line: r.line, options: [] };
    const wrong: string[] = [];
    if (r.cells.length > header.length && r.cells.slice(header.length).some((c) => c.trim() !== ''))
      warnings.push(`Line ${r.line} has more values than there are columns (an unquoted ${JSON.stringify(delimiter)} in the text?)`);
    fields.forEach((f, i) => {
      const v = (r.cells[i] ?? '').trim();
      if (!f || v === '') return;
      switch (f) {
        case 'options': q.options.push(...splitOptions(v)); break;
        case 'option': q.options.push(v); break;
        case 'wrong': wrong.push(v); break;
        case 'isTrap': q.isTrap = truthy(v); break;
        default: (q as unknown as Record<string, string>)[f] = v;
      }
    });
    // Letter answers ("B") refer to option columns
    if (q.correctAnswer && /^[A-Da-d]$/.test(q.correctAnswer) && q.options.length >= 2) {
      q.correctAnswer = q.options['abcd'.indexOf(q.correctAnswer.toLowerCase())] ?? q.correctAnswer;
    }
    if (wrong.length) q.options = [...(q.options.length ? q.options : q.correctAnswer ? [q.correctAnswer] : []), ...wrong];
    questions.push(q);
  }
  return { parser: `delimited(${delimiter === '\t' ? 'tab' : delimiter})`, version: '1', questions, warnings };
};

/* ------------------------------------------------------------------------------------------------ */
/* JSON                                                                                              */
/* ------------------------------------------------------------------------------------------------ */

const isObject = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const asString = (v: unknown) => (typeof v === 'string' ? v : v === undefined || v === null ? undefined : String(v));

const fromObject = (q: Record<string, unknown>, row: number, category?: string, difficulty?: string): ParsedQuestion => ({
  row,
  sourceRef: asString(q.id),
  category: asString(q.category) ?? category,
  subCategory: asString(q.subCategory ?? q.sub_category),
  difficulty: asString(q.difficulty) ?? difficulty,
  questionType: asString(q.questionType ?? q.question_type),
  isTrap: q.isTrap === undefined && q.is_trap === undefined ? undefined : truthy(String(q.isTrap ?? q.is_trap)),
  question: asString(q.question),
  options: Array.isArray(q.options) ? q.options.map((o) => asString(o) ?? '') : [],
  correctAnswer: asString(q.correctAnswer ?? q.answer),
  explanation: asString(q.explanation),
  funFact: asString(q.funFact),
});

/**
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

/* ------------------------------------------------------------------------------------------------ */
/* Wording repairs                                                                                   */
/* ------------------------------------------------------------------------------------------------ */

const VERB_AFTER_NAME = /^(is|are|was|were|does|do|did|can|has|have|had)\b/i;
const RELATIVE_AFTER_NOUN = /^(?:\S+\s+){1,4}?(who|whose|that|which|where|when)\b/i;
const PREPOSITION_AFTER_NOUN =
  /^(?:\S+\s+){1,2}?(of|in|from|for|with|on|at|known|called|described|associated|nicknamed|named)\b/i;
const AUXILIARY = /\b(is|are|was|were|does|do|did|has|have|had)\b/i;

/**
 * Some generated files phrase questions as "Name the <thing> ...?" which often reads badly
 * ("Name the is the highest hand in poker?", "Name the artist released 'Royals'?"). Those are reworded to
 * "What is ...?" / "Which artist released ...?". Ones that already read well ("Name the author of X?",
 * "Name the director of Inception.") are left alone. Returns the new text,
 * or undefined when nothing changed.
 */
export const tidyQuestionText = (text: string): string | undefined => {
  const m = /^\s*name the\s+(.+\?)\s*$/i.exec(text);
  if (!m) return undefined;
  const rest = m[1];
  if (VERB_AFTER_NAME.test(rest)) return `What ${rest}`;
  // Reads fine as an instruction: "Name the author of X?", "Name the artist who recorded X?"
  // (but not "Name the type of lens is used for ...?", which has its own verb)
  if (RELATIVE_AFTER_NOUN.test(rest) || (PREPOSITION_AFTER_NOUN.test(rest) && !AUXILIARY.test(rest))) return undefined;
  // "Name the artist released X?" -> "Which artist released X?"
  return `Which ${rest}`;
};

/** Applies tidyQuestionText to every question; returns how many were reworded. */
export const tidyQuestions = (questions: ParsedQuestion[]): number => {
  let n = 0;
  for (const q of questions) {
    const t = q.question ? tidyQuestionText(q.question) : undefined;
    if (t) { q.question = t; n++; }
  }
  return n;
};

/* ------------------------------------------------------------------------------------------------ */

/** Chooses a parser from --format, the file extension, or the content (for .txt files). */
export const pickParser = (file: string, text: string, format?: string): Parser => {
  const kind = (format ?? path.extname(file).slice(1)).toLowerCase();
  if (kind === 'json') return parseJson;
  if (kind === 'csv' || kind === 'tsv' || kind === 'delimited') return parseDelimited;
  if (kind === 'txt' || kind === 'text' || kind === '') {
    if (text.trimStart().startsWith('[') || text.trimStart().startsWith('{')) return parseJson;
    if (looksDelimited(text)) return parseDelimited;
    throw new Error(
      `"${path.basename(file)}" is not a table with a header row (question, answer, ...). ` +
        'This text layout is not supported yet: send a sample so a parser can be added.',
    );
  }
  throw new Error(`Don't know how to read "${path.basename(file)}". Use --format csv, txt or json.`);
};
