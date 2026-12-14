#!/usr/bin/env python3
"""Turn TV quiz clue archive facts into NEW QuizBlitz questions, in batches of 50,000 clues.

Source: the jwolle1/jeopardy_clue_dataset TSVs on GitHub (about 544,000 clues from a long-running US TV quiz,
seasons 1-42, J-Archive-derived, kids and teen tournament weeks included). The data belongs to the show's
producers and the dataset asks not to be used for a public product, so it is used ONLY as a source of facts
(subject + answer). Every question is written afresh; no clue wording reaches the output, and neither the show's
name nor its branding appears in any question or credit.

  1. prepare   python3 jeopardy.py prepare <combined_season1-42.tsv> <bank folder> <work folder> [batch]
     Takes clue rows (batch-1)*50000 .. batch*50000 (batch defaults to 1), drops wordplay categories,
     media-dependent, time-sensitive, long-answer and duplicate clues, and facts the bank already has, then
     writes facts_NN.tsv chunks (ref, band, show_category, clue, answer) for rewriting. The band is the allowed
     difficulty range worked out from the clue's place on the board (see band()).
  2. rewrite   Each chunk is rewritten by Claude following REWRITE_BRIEF.md plus JEOPARDY_BRIEF.md.
     Output: TSVs with columns ref, keep, question, answer, category, sub_category, difficulty, reason.
  3. build     python3 jeopardy.py build <work folder> <bank folder> <output folder> <rewrite TSVs...>
     Same checks as opentriviaqa.py build (shares a 5-word run with the clue, answer given away, dedupe against
     the bank and itself) plus difficulty must sit inside the band or one step easier. Writes
     jeo_bNN_<category>.csv files and jeo_bNN_dropped.csv (refs and reasons only, next to the output folder).

The bank folder should hold every question CSV already imported (project CSVs, expansion, Mintaka,
OpenTriviaQA, Open Trivia DB and earlier clue batches).
"""
import csv
import hashlib
import os
import re
import sys
from collections import Counter, defaultdict

import opentriviaqa as otqa

BATCH_SIZE = 50000
BANK_SKIP = r"dropped|review|summary|totals|^facts_"

# Categories whose clues are mostly wordplay, letter games or dated news.
WORDPLAY_CAT = re.compile(
    r"\d+[- ]LETTER|LETTER|RHYME|BEFORE (&|AND) AFTER|ANAGRAM|CROSSWORD|STARTS? WITH|BEGINS? WITH|ENDS? (WITH|IN)|"
    r"SOUNDS? LIKE|HOMONYM|HOMOPHONE|SPELL|\bPUNS?\b|ALPHABET|VOWEL|CONSONANT|HIDDEN|JUMBLE|SCRAMBL|PALINDROM|"
    r"BACKWARD|REVERSE|ACROSTIC|PREFIX|SUFFIX|\"|'S IN|WORDS? WITHIN|WORD PLAY|WORDPLAY|"
    r"CURRENT EVENTS|\bNEWS\b|HEADLINES|THIS YEAR|LAST YEAR|ELECTION 19|CAMPAIGN 19|19\d\d IN REVIEW", re.I)
MEDIA = re.compile(r"\b(seen here|shown here|pictured|this photo|picture|you hear|heard here|listen|clue crew|"
                   r"video|audio|map|diagram)\b|\[|\(.*(reads|reports|presents|shows) ", re.I)
DATED = re.compile(r"\b(recent(ly)?|current(ly)?|now|nowadays|today|this (year|season|week|month)|last (year|season|"
                   r"week|month)|next (year|season)|so far|to date|latest|newest|upcoming|presently|still|alive|"
                   r"living|incumbent|reigning|defending|population|richest|record|all[- ]time|ranked|ranking|"
                   r"best[- ]selling|highest[- ]grossing|box office|salary|net worth|age \d+|\d+[- ]year[- ]old|"
                   r"will be|is expected|plans to|soon)\b", re.I)
KIDS = re.compile(r"\b(kids|teen|back to school|college)\b", re.I)


def clean(s):
    s = s.replace('\\"', '"').replace("\\'", "'").replace("\\", "")
    return re.sub(r"\s+", " ", s).strip()


def ref_for(r):
    key = "|".join((r["air_date"], r["category"], r["answer"]))
    return f"jeo-{hashlib.sha1(key.encode('utf-8')).hexdigest()[:10]}"


def band(r):
    """Allowed difficulty range from the clue's board position (row 1-5), round and audience.

    Board values doubled on 2001-11-26, so the row is value / base (round 2 uses twice the base). Daily Double
    clues keep their board value. Final round clues count as the hardest row. Kids and teen weeks are one step
    easier."""
    rnd = r["round"]
    try:
        value = int(r["clue_value"] or 0)
    except ValueError:
        value = 0
    base = 100 if r["air_date"] < "2001-11-26" else 200
    if rnd == "1":
        row = max(1, min(5, round(value / base))) if value else 3
        lo, hi = (1, 2) if row <= 2 else (2, 3)
    elif rnd == "2":
        row = max(1, min(5, round(value / (2 * base)))) if value else 3
        lo, hi = (2, 3) if row <= 2 else (3, 4)
    else:
        lo, hi = 3, 4
    if KIDS.search(r.get("notes", "")):
        lo, hi = max(1, lo - 1), max(2, hi - 1)
    return f"{lo}-{hi}"


def screen(r):
    cat, q, a = r["category"], r["clue"], r["answer"]
    if not q or not a:
        return "empty"
    if WORDPLAY_CAT.search(cat):
        return "wordplay/news category"
    if MEDIA.search(q) or MEDIA.search(r.get("comments", "")):
        return "needs media"
    if len(a) > otqa.MAX_A:
        return "answer too long"
    if DATED.search(q):
        return "time-sensitive"
    if re.search(r"\b(19[89]\d|20\d\d)\b", q):
        return "time-sensitive"
    if re.search(r'"[^"]*\b[a-z]+"[a-z]|[a-z]"[a-z]+\b', q):
        return "pun in clue"
    if len(q.split()) < 3:
        return "too little context"
    return None


def load_source(path, batch):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    rows = rows[(batch - 1) * BATCH_SIZE: batch * BATCH_SIZE]
    out = []
    for r in rows:
        x = {k: clean(v or "") for k, v in r.items()}
        x["clue"], x["ref"] = x.pop("answer"), None
        x["answer"] = x.pop("question")
        x["ref"] = ref_for(dict(air_date=x["air_date"], category=x["category"], answer=x["clue"]))
        x["band"] = band(x)
        out.append(x)
    return out


def prepare(src, bank_folder, work, batch=1, chunk=500):
    items = load_source(src, batch)
    bank, nbank = otqa.load_bank(bank_folder, BANK_SKIP)
    dropped, keep, seen, mine = [], [], set(), defaultdict(list)
    for x in items:
        reason = screen(x)
        if not reason:
            na = otqa.norm_ans(re.sub(r"[()]", "", x["answer"]))
            ws = otqa.key_words(x["clue"]) - set(na.split())
            k = (otqa.norm(x["clue"]), na)
            if x["ref"] in seen or k in seen:
                reason = "duplicate in source"
            elif otqa.overlaps(ws, bank.get(na, [])):
                reason = "already in bank"
            elif otqa.overlaps(ws, mine.get(na, [])):
                reason = "near duplicate in source"
            else:
                seen.update((k, x["ref"]))
                mine[na].append(ws)
                keep.append(x)
        if reason:
            dropped.append((x["ref"], "prepare", reason))
    os.makedirs(work, exist_ok=True)
    for n in range(0, len(keep), chunk):
        with open(os.path.join(work, f"facts_{n // chunk:02d}.tsv"), "w", encoding="utf-8") as f:
            f.write("ref\tband\tshow_category\tclue\tanswer\n")
            for x in keep[n:n + chunk]:
                f.write("\t".join(s.replace("\t", " ") for s in
                                  (x["ref"], x["band"], x["category"], x["clue"], x["answer"])) + "\n")
    with open(os.path.join(work, "prepare_dropped.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ref", "stage", "reason"])
        w.writerows(dropped)
    with open(os.path.join(work, "batch.txt"), "w") as f:
        f.write(str(batch))
    print(f"batch {batch}: {len(items)} clues, {nbank} bank questions; {len(keep)} facts to rewrite")
    print(Counter(r for _, _, r in dropped).most_common())
    print(Counter(x["band"] for x in keep))


def build(work, bank_folder, out, rewrite_files):
    batch = int(open(os.path.join(work, "batch.txt")).read().strip() or 1)
    source = (f"Fact from a TV quiz clue archive (jwolle1 dataset, batch {batch}); question newly written, "
              "no clue wording kept")
    facts = {}
    for f in sorted(os.listdir(work)):
        if f.startswith("facts_") and f.endswith(".tsv"):
            for line in open(os.path.join(work, f), encoding="utf-8").read().splitlines()[1:]:
                ref, bnd, cat, q, a = line.split("\t")[:5]
                facts[ref] = dict(band=bnd, cat=cat, q=q, a=a)
    rewrites = {}
    for f in rewrite_files:
        for line in open(f, encoding="utf-8").read().splitlines()[1:]:
            p = (line.split("\t") + [""] * 8)[:8]
            if p[0] in facts:
                rewrites[p[0]] = p
    bank, _ = otqa.load_bank(bank_folder, BANK_SKIP)
    dropped, kept, mine = [], [], defaultdict(list)
    dropped += [(r, "rewrite", "not rewritten") for r in facts if r not in rewrites]
    for ref, (_, keep, q, a, cat, sub, diff, reason) in rewrites.items():
        if keep.strip() != "1":
            dropped.append((ref, "rewrite", reason.strip() or "dropped"))
            continue
        q, a, sub, diff = otqa.tidy(q), a.strip(), sub.strip() or "General", diff.strip()
        fact = facts[ref]
        lo, hi = fact["band"].split("-")
        na = otqa.norm_ans(a)
        why = None
        if cat not in otqa.CATEGORIES:
            why = f"unknown category {cat}"
        elif diff not in ("1", "2", "3", "4") or not str(max(1, int(lo) - 1)) <= diff <= hi:
            why = "difficulty outside band"
        elif not a or len(a) > otqa.MAX_A or not q.endswith("?") or len(q) > otqa.MAX_Q:
            why = "format"
        elif not re.search(r"\w", a):  # the importer rejects symbol-only answers such as "@"
            why = "answer has no letters or digits"
        elif re.search(r"\b(these|the following|this clue|jeopardy)\b", q, re.I):
            why = "refers to options or the show"
        elif otqa.too_close(q, fact["q"], a):
            why = "wording too close to original"
        elif len(na) > 3 and f" {na} " in f" {otqa.norm(q)} ":
            why = "answer given in question"
        if not why:
            ws = otqa.key_words(q) - set(na.split())
            if otqa.overlaps(ws, bank.get(na, [])):
                why = "already in bank"
            elif otqa.overlaps(ws, mine.get(na, [])):
                why = "duplicate of another new question"
            else:
                mine[na].append(ws)
        if why:
            dropped.append((ref, "build", why))
            continue
        kept.append(dict(id=ref, question=q, answer=a, wrong1="", category=cat, sub_category=sub,
                         difficulty=int(diff), question_type="direct", is_trap="False", source=source))
    os.makedirs(out, exist_ok=True)
    by_cat = defaultdict(list)
    for r in kept:
        by_cat[r["category"]].append(r)
    cols = ["id", "question", "answer", "wrong1", "category", "sub_category", "difficulty", "question_type",
            "is_trap", "source"]
    prefix = f"jeo_b{batch:02d}_"
    for cat, rows in sorted(by_cat.items()):
        name = prefix + re.sub(r"[^a-z0-9]+", "_", cat.lower()).strip("_") + ".csv"
        with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(sorted(rows, key=lambda r: (r["sub_category"], r["difficulty"], r["id"])))
        print(f"{name}: {len(rows)}")
    prep = os.path.join(work, "prepare_dropped.csv")
    if os.path.exists(prep):
        dropped += [tuple(r) for r in list(csv.reader(open(prep, encoding="utf-8")))[1:]]
    with open(os.path.join(os.path.dirname(os.path.abspath(out)), f"{prefix}dropped.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ref", "stage", "reason"])
        w.writerows(sorted(dropped))
    print(f"kept {len(kept)}, dropped {len(dropped)}")
    print(Counter(r for _, s, r in dropped if s == "build").most_common())
    print(Counter(r["difficulty"] for r in kept))


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "prepare":
        prepare(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 1)
    elif len(sys.argv) >= 6 and sys.argv[1] == "build":
        build(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
    else:
        sys.exit(__doc__)
