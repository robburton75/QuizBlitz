"""Shared helpers for writing question CSVs in the QuizBlitz import layout."""
import csv, os, re

OUT = os.environ.get("QUIZ_EXPANSION_OUT", "/mnt/project-files/question-import/expansion")
HEADER = ["id", "question", "answer", "category", "sub_category", "difficulty",
          "question_type", "is_trap", "source"]


class Bank:
    def __init__(self, filename, category, source="Original (QuizBlitz), facts checked against reference sources"):
        self.filename = filename
        self.category = category
        self.source = source
        self.rows = []
        self.seen = set()

    def add(self, sub, diff, q, a, trap=False, source=None, qtype="direct"):
        q = re.sub(r"\s+", " ", q).strip()
        a = re.sub(r"\s+", " ", str(a)).strip()
        assert q and a, (q, a)
        assert diff in (1, 2, 3, 4), (q, diff)
        if not q.endswith(("?", ".", ":")):
            q += "?"
        key = (q.lower(), a.lower())
        if key in self.seen:
            return
        self.seen.add(key)
        self.rows.append([q, a, self.category, sub, diff, qtype,
                          "True" if trap else "False", source or self.source])

    def write(self):
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, self.filename)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(HEADER)
            for i, r in enumerate(self.rows, 1):
                w.writerow([i] + r)
        print(f"{self.filename}: {len(self.rows)} rows")
        return len(self.rows)


def table(text, n=None, sep="|"):
    """Parse a compact pipe-separated table (one record per line, # comments allowed)."""
    out = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split(sep)]
        if n is not None:
            assert len(parts) == n, (line, len(parts), n)
        out.append(parts)
    return out
