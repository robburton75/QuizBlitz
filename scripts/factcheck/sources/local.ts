/** Checks that need no source: arithmetic, anagrams and missing-vowel puzzles are worked out directly. */

/** Evaluates a simple arithmetic question; null when it is not one. */
export const arithmetic = (question: string): number | null => {
  const q = question
    .replace(/[×xX✕]/g, '*')
    .replace(/[÷]/g, '/')
    .replace(/[−–—]/g, '-')
    .replace(/,(?=\d{3}\b)/g, '');
  let m = q.match(/^(?:what is|what's|calculate|work out|solve)\s+(.+?)\s*(?:=\s*)?\??$/i);
  if (m) {
    const expr = m[1]
      .replace(/\bplus\b/gi, '+')
      .replace(/\bminus\b/gi, '-')
      .replace(/\b(times|multiplied by)\b/gi, '*')
      .replace(/\bdivided by\b/gi, '/')
      .replace(/\bsquared\b/gi, '^2')
      .replace(/\bcubed\b/gi, '^3')
      .replace(/\bthe square root of\s*(\d+(?:\.\d+)?)/gi, 'sqrt($1)')
      .replace(/\bsquare root of\s*(\d+(?:\.\d+)?)/gi, 'sqrt($1)')
      .replace(/√\s*(\d+(?:\.\d+)?)/g, 'sqrt($1)')
      .replace(/(\d+(?:\.\d+)?)\s*% of\s*(\d+(?:\.\d+)?)/gi, '($1/100*$2)');
    return evaluate(expr);
  }
  m = q.match(/^(multiply|add|subtract|divide)\s+(\d+(?:\.\d+)?)\s+(?:by|and|to|from)\s+(\d+(?:\.\d+)?)\.?\??$/i);
  if (m) {
    const [a, b] = [Number(m[2]), Number(m[3])];
    switch (m[1].toLowerCase()) {
      case 'multiply':
        return a * b;
      case 'add':
        return a + b;
      case 'subtract':
        return b - a; // "subtract 5 from 12"
      case 'divide':
        return a / b;
    }
  }
  return null;
};

/** A tiny, safe expression evaluator: numbers, + - * / ^, brackets and sqrt(). No eval(). */
export const evaluate = (expr: string): number | null => {
  const tokens = expr.replace(/\s+/g, '').match(/sqrt|\d+(?:\.\d+)?|[-+*/^()]/g);
  if (!tokens || tokens.join('') !== expr.replace(/\s+/g, '')) return null;
  let i = 0;
  const peek = () => tokens[i];
  const next = () => tokens[i++];
  const primary = (): number => {
    const t = next();
    if (t === '-') return -primary();
    if (t === '(') {
      const v = sum();
      if (next() !== ')') throw new Error('bracket');
      return v;
    }
    if (t === 'sqrt') {
      if (next() !== '(') throw new Error('sqrt');
      const v = sum();
      if (next() !== ')') throw new Error('bracket');
      return Math.sqrt(v);
    }
    const n = Number(t);
    if (!Number.isFinite(n)) throw new Error('number');
    return n;
  };
  const power = (): number => {
    const b = primary();
    if (peek() === '^') {
      next();
      return b ** power();
    }
    return b;
  };
  const product = (): number => {
    let v = power();
    while (peek() === '*' || peek() === '/') v = next() === '*' ? v * power() : v / power();
    return v;
  };
  const sum = (): number => {
    let v = product();
    while (peek() === '+' || peek() === '-') v = next() === '+' ? v + product() : v - product();
    return v;
  };
  try {
    const v = sum();
    return i === tokens.length && Number.isFinite(v) ? v : null;
  } catch {
    return null;
  }
};

const letters = (s: string) =>
  s
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/[^a-z]/g, '');

export const isAnagram = (a: string, b: string) => {
  const x = letters(a);
  const y = letters(b);
  return x.length > 0 && x !== y && [...x].sort().join('') === [...y].sort().join('');
};

/** "NTHRLNDS" for Netherlands: the answer's consonants in order (Y counted either way). */
export const fitsMissingVowels = (puzzle: string, answer: string) => {
  const p = letters(puzzle);
  const strip = (s: string, y: boolean) => letters(s).replace(y ? /[aeiouy]/g : /[aeiou]/g, '');
  return p.length > 0 && (strip(answer, false) === p || strip(answer, true) === p.replace(/y/g, ''));
};

/** A numeric answer such as "475", "1,024", "0.5", "1/2" or "25%"; null if it is not a number. */
export const numericAnswer = (answer: string): number | null => {
  const a = answer.trim().replace(/,(?=\d{3}\b)/g, '').replace(/\s+/g, '');
  const pct = a.match(/^(-?\d+(?:\.\d+)?)%$/);
  if (pct) return Number(pct[1]);
  return /^[-\d.+*/^()]+$/.test(a) ? evaluate(a) : null;
};
