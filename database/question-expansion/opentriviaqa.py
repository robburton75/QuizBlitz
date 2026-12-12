#!/usr/bin/env python3
"""Turn OpenTriviaQA facts into NEW QuizBlitz questions.

OpenTriviaQA (uberspot, CC BY-SA 4.0): https://github.com/uberspot/OpenTriviaQA
(also mirrored on Hugging Face as kth8/OpenTriviaQA). Where its questions originally came from is unclear,
so the set is used ONLY as a source of facts: no original wording or wrong answers reach the output.

Three steps:

  1. prepare   python3 opentriviaqa.py prepare <OpenTriviaQA/categories> <bank folder> <work folder>
     Parses the source, drops unsuitable items (true/false, "all/none of these", needs pictures/audio/options,
     negative "which is NOT", counts, time-sensitive, long answers), drops facts the bank already has
     (same answer + most key words), and writes facts_NN.tsv chunks (ref, source_category, original_question,
     answer) for rewriting. These chunks are internal working files and are never imported.

  2. rewrite   Each chunk is given to Claude with REWRITE_BRIEF.md (next to this script): for every fact it writes
     a brand-new question in its own words, a clean answer, category, sub-category and difficulty 1-4, or drops
     the fact (doubtful, out of date, ambiguous, too obscure, needs options...). Output: rewrite TSVs with
     columns ref, keep, question, answer, category, sub_category, difficulty, reason.

  3. build     python3 opentriviaqa.py build <work folder> <bank folder> <output folder> <rewrite TSVs...>
     Checks every rewrite against its original (rejects any that share a 5-word run outside proper names,
     or more than half their 3-word runs, or mention the answer), dedupes the new questions against the bank and
     each other, and writes one import CSV per category plus otqa_dropped.csv (refs and reasons only).
     When a ref appears in several rewrite files, the last one wins (used for retries).
"""
import csv
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict

SOURCE = "Fact from OpenTriviaQA (CC BY-SA 4.0, github.com/uberspot/OpenTriviaQA); question newly written"
CATEGORIES = ["Geography", "History", "Science", "Sport", "General Knowledge", "Mythology", "Music", "Film",
              "Television", "Celebrity", "Entertainment", "Literature", "Language", "Art", "Natural World",
              "Technology", "Food & Drink", "Hobbies & Pastimes"]
MAX_Q, MAX_A = 170, 40

TIME = re.compile(
    r"\b(current(ly)?|now|nowadays|today|present(ly)?|still|so far|to date|as of|latest|newest|most recent|"
    r"recent(ly)?|upcoming|next|this (year|season|decade)|last (year|season)|alive|living|incumbent|reigning|"
    r"defending|population|populous|net worth|richest|highest[- ]paid|salary|followers|subscribers|views|"
    r"box office|highest[- ]grossing|grossing|best[- ]selling|ranked|ranking|how old is|is (he|she) married|"
    r"dating|girlfriend|boyfriend|plays for|play for|signed|contract|20[012]\d|tallest building|record|"
    r"all[- ]time|holds? the|has won the most|most (wins|goals|titles|points|medals|career)|career)\b", re.I)
MEDIA = re.compile(r"\b(listen|track|picture|pictured|photo|image|clip|audio|shown|below|above|the following|"
                   r"following)\b", re.I)
NEG = re.compile(r"\b(not|never|except|isn't|wasn't|doesn't|didn't|aren't|weren't|false)\b", re.I)
BADANS = re.compile(r"^(all|none|both|neither)( of)?( (these|the above|them|above))?$|^(true|false|yes|no)$|"
                    r"^(all|none) of", re.I)
STOP = set("a an the of in on at to for by with from and or is was were are be been which what who whom whose "
           "where when how this that these those it its his her their he she they did does do as into name named "
           "called known one first famous following".split())


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower().replace("&", "and")).strip()


def norm_ans(s):
    return re.sub(r"^(the|a|an) ", "", norm(s))


def key_words(s):
    return {w for w in norm(s).split() if w not in STOP and len(w) > 2}


def overlaps(ws, others, threshold=0.5):
    for w2 in others:
        if ws and w2 and len(ws & w2) / min(len(ws), len(w2)) >= threshold:
            return True
    return False


def ref_for(cat, q):
    return f"otqa-{cat}-{hashlib.sha1(q.encode('utf-8')).hexdigest()[:10]}"


# ------------------------------------------------------------------------------------------------
# Source and bank
# ------------------------------------------------------------------------------------------------

def parse_source(folder):
    out = []
    for cat in sorted(os.listdir(folder)):
        txt = open(os.path.join(folder, cat), encoding="utf-8", errors="replace").read()
        for blk in re.split(r"\n(?=#Q )", txt):
            lines = blk.strip().split("\n")
            if not lines or not lines[0].startswith("#Q"):
                continue
            q, i = [], 0
            while i < len(lines) and not lines[i].startswith("^"):
                q.append(lines[i][3:] if i == 0 else lines[i])
                i += 1
            if i >= len(lines):
                continue
            opts = [l[2:].strip() for l in lines[i + 1:] if re.match(r"^[A-Z] ", l)]
            question = " ".join(x.strip() for x in q).strip()
            out.append(dict(cat=cat, q=question, a=lines[i][1:].strip(), opts=opts, ref=ref_for(cat, question)))
    return out


def load_bank(folder, skip=r"dropped|review|summary|totals|otqa_"):
    """(question, answer) pairs from every import CSV under the folder (the project's question files).
    Files whose name matches the `skip` pattern are ignored."""
    rows = []
    for dp, _, files in os.walk(folder):
        for f in files:
            if not f.endswith(".csv") or re.search(skip, f):
                continue
            try:
                raw = open(os.path.join(dp, f), "rb").read().decode("utf-8-sig", errors="replace")
                r = csv.DictReader(raw.splitlines())
                low = {k.lower().strip(): k for k in (r.fieldnames or [])}
                qk = next((low[k] for k in ("question", "question_text", "q") if k in low), None)
                ak = next((low[k] for k in ("answer", "correct_answer", "correct") if k in low), None)
                if qk and ak:
                    rows += [(x[qk] or "", x[ak] or "") for x in r]
            except (OSError, csv.Error):
                pass
    index = defaultdict(list)
    for q, a in rows:
        na = norm_ans(a)
        index[na].append(key_words(q) - set(na.split()))
    return index, len(rows)


# ------------------------------------------------------------------------------------------------
# Step 1: prepare
# ------------------------------------------------------------------------------------------------

def screen(x):
    q, a = x["q"], x["a"]
    if len(x["opts"]) < 3:
        return "true/false"
    if BADANS.search(a):
        return "all/none answer"
    if norm(a) not in map(norm, x["opts"]):
        return "answer not in options"
    if len(a) > MAX_A:
        return "answer too long"
    if MEDIA.search(q):
        return "needs media/options"
    if NEG.search(q):
        return "negative question"
    if TIME.search(q):
        return "time-sensitive"
    if re.search(r"\b(how many|how much)\b", q, re.I) and not re.search(r"\b(year|when)\b", q, re.I):
        return "count"
    return None


def prepare(src_folder, bank_folder, work, chunk=650):
    items = parse_source(src_folder)
    bank, nbank = load_bank(bank_folder)
    dropped, keep, seen, mine = [], [], set(), defaultdict(list)
    for x in items:
        reason = screen(x)
        if not reason:
            k = (norm(x["q"]), norm(x["a"]))
            na = norm_ans(x["a"])
            ws = key_words(x["q"]) - set(na.split())
            if k in seen:
                reason = "duplicate in source"
            elif overlaps(ws, bank.get(na, [])):
                reason = "already in bank"
            elif overlaps(ws, mine.get(na, [])):
                reason = "near duplicate in source"
            else:
                seen.add(k)
                mine[na].append(ws)
                keep.append(x)
        if reason:
            dropped.append((x["ref"], "prepare", reason))
    os.makedirs(work, exist_ok=True)
    for n in range(0, len(keep), chunk):
        with open(os.path.join(work, f"facts_{n // chunk:02d}.tsv"), "w", encoding="utf-8") as f:
            f.write("ref\tsource_category\toriginal_question\tanswer\n")
            for x in keep[n:n + chunk]:
                f.write("\t".join(s.replace("\t", " ") for s in (x["ref"], x["cat"], x["q"], x["a"])) + "\n")
    with open(os.path.join(work, "prepare_dropped.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ref", "stage", "reason"])
        w.writerows(dropped)
    print(f"{len(items)} source questions, {nbank} bank questions; {len(keep)} facts to rewrite")
    print(Counter(r for _, _, r in dropped).most_common())


# ------------------------------------------------------------------------------------------------
# Step 3: build
# ------------------------------------------------------------------------------------------------

def toks(s):
    return re.findall(r"[a-z0-9']+", s.lower())


def ngrams(t, n):
    return {tuple(t[i:i + n]) for i in range(len(t) - n + 1)}


GENERIC = {"the", "a", "an", "of", "in", "on", "at", "to", "for", "by", "with", "from", "and", "or", "is", "was",
           "what", "which", "who", "did", "does", "do", "as", "his", "her", "their", "its", "this", "that", "name"}


def too_close(new_q, orig_q, answer):
    """True if the new question copies the original's wording."""
    nt, ot = toks(new_q), toks(orig_q)
    at = toks(answer)
    proper = {w.lower() for w in re.findall(r"[A-Za-z0-9']+", orig_q[1:]) if w[0].isupper() or w[0].isdigit()}
    proper |= set(at)
    for g in ngrams(nt, 5) & ngrams(ot, 5):
        if sum(1 for w in g if w not in proper and w not in GENERIC) >= 2:
            return True
    tri = ngrams(nt, 3)
    return bool(tri) and len(tri & ngrams(ot, 3)) / len(tri) > 0.5


def tidy(q):
    q = q.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    q = re.sub(r"\s+", " ", q).strip()
    return q[0].upper() + q[1:] if q else q


def build(work, bank_folder, out, rewrite_files):
    facts = {}
    for f in sorted(os.listdir(work)):
        if f.startswith("facts_") and f.endswith(".tsv"):
            for line in open(os.path.join(work, f), encoding="utf-8").read().splitlines()[1:]:
                ref, cat, q, a = line.split("\t")[:4]
                facts[ref] = dict(cat=cat, q=q, a=a)
    rewrites = {}
    for f in rewrite_files:
        for line in open(f, encoding="utf-8").read().splitlines()[1:]:
            p = (line.split("\t") + [""] * 8)[:8]
            if p[0] in facts:
                rewrites[p[0]] = p
    bank, _ = load_bank(bank_folder)
    dropped, kept, mine = [], [], defaultdict(list)
    missing = [r for r in facts if r not in rewrites]
    dropped += [(r, "rewrite", "not rewritten") for r in missing]
    for ref, (_, keep, q, a, cat, sub, diff, reason) in rewrites.items():
        if keep.strip() != "1":
            dropped.append((ref, "rewrite", reason.strip() or "dropped"))
            continue
        q, a, sub = tidy(q), a.strip(), sub.strip() or "General"
        orig = facts[ref]["q"]
        na = norm_ans(a)
        why = None
        if cat not in CATEGORIES:
            why = f"unknown category {cat}"
        elif diff.strip() not in ("1", "2", "3", "4"):
            why = "bad difficulty"
        elif not a or len(a) > MAX_A or not q.endswith("?") or len(q) > MAX_Q:
            why = "format"
        elif re.search(r"\b(these|the following)\b", q, re.I):
            why = "refers to options"
        elif too_close(q, orig, a):
            why = "wording too close to original"
        elif len(na) > 3 and f" {na} " in f" {norm(q)} ":
            why = "answer given in question"
        if not why:
            ws = key_words(q) - set(na.split())
            if overlaps(ws, bank.get(na, [])):
                why = "already in bank"
            elif overlaps(ws, mine.get(na, [])):
                why = "duplicate of another new question"
            else:
                mine[na].append(ws)
        if why:
            dropped.append((ref, "build", why))
            continue
        kept.append(dict(id=ref, question=q, answer=a, wrong1="", category=cat, sub_category=sub,
                         difficulty=int(diff), question_type="direct", is_trap="False", source=SOURCE))
    os.makedirs(out, exist_ok=True)
    by_cat = defaultdict(list)
    for r in kept:
        by_cat[r["category"]].append(r)
    cols = ["id", "question", "answer", "wrong1", "category", "sub_category", "difficulty", "question_type",
            "is_trap", "source"]
    for cat, rows in sorted(by_cat.items()):
        name = "otqa_" + re.sub(r"[^a-z0-9]+", "_", cat.lower()).strip("_") + ".csv"
        with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(sorted(rows, key=lambda r: (r["sub_category"], r["difficulty"], r["id"])))
        print(f"{name}: {len(rows)}")
    with open(os.path.join(os.path.dirname(os.path.abspath(out)), "otqa_dropped.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ref", "stage", "reason"])
        w.writerows(sorted(dropped))
    print(f"kept {len(kept)}, dropped {len(dropped)}")
    print(Counter(r for _, s, r in dropped if s == "build").most_common())


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "prepare":
        prepare(sys.argv[2], sys.argv[3], sys.argv[4])
    elif len(sys.argv) >= 6 and sys.argv[1] == "build":
        build(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
    else:
        sys.exit(__doc__)
