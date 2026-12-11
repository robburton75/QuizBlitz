#!/usr/bin/env python3
"""Turn Open Trivia DB facts into NEW QuizBlitz questions.

Open Trivia DB (opentdb.com, CC BY-SA 4.0): about 5,300 verified, user-submitted questions rated easy, medium or
hard. Like OpenTriviaQA, it is used ONLY as a source of facts: every question is written afresh from the fact, so
no original wording or wrong answers reach the bank and the share-alike terms don't carry over to it.

  0. download  python3 opentdb_download.py opentdb_all.json
  1. prepare   python3 opentdb.py prepare opentdb_all.json <bank folder> <work folder>
     Drops true/false, "all/none of these", picture/option-dependent, "which is NOT", count, time-sensitive and
     long-answer items, and facts the bank already has (same answer + most key words; the bank folder should hold
     every imported CSV, including Mintaka and OpenTriviaQA). Writes facts_NN.tsv chunks
     (ref, source_category, source_difficulty, original_question, answer) for rewriting.
  2. rewrite   Each chunk is rewritten by Claude following REWRITE_BRIEF.md plus the difficulty rule below.
     Output: TSVs with columns ref, keep, question, answer, category, sub_category, difficulty, reason.
  3. build     python3 opentdb.py build <work folder> <bank folder> <output folder> <rewrite TSVs...>
     Same checks as opentriviaqa.py build (wording too close, answer given away, dedupe against bank and itself),
     plus the difficulty must sit in the band for the source rating. Writes otdb_<category>.csv files and
     otdb_dropped.csv.

Difficulty: easy -> 1 or 2, medium -> 2 or 3, hard -> 3 or 4 (the rewrite picks within the band).
"""
import csv
import hashlib
import html
import json
import os
import re
import sys
from collections import Counter, defaultdict

import opentriviaqa as otqa

SOURCE = "Fact from Open Trivia DB (CC BY-SA 4.0, opentdb.com); question newly written"
BAND = {"easy": ("1", "2"), "medium": ("2", "3"), "hard": ("3", "4")}


def ref_for(q):
    return f"otdb-{hashlib.sha1(q.encode('utf-8')).hexdigest()[:10]}"


def parse_source(path):
    out = []
    for x in json.load(open(path, encoding="utf-8")):
        q = html.unescape(x["question"]).strip()
        a = html.unescape(x["correct_answer"]).strip()
        wrong = [html.unescape(w).strip() for w in x.get("incorrect_answers", [])]
        opts = wrong + [a] if x.get("type") == "multiple" else []
        out.append(dict(cat=x["category"], diff=x["difficulty"], q=q, a=a, opts=opts, ref=ref_for(q)))
    return out


def prepare(src, bank_folder, work, chunk=450):
    items = parse_source(src)
    bank, nbank = otqa.load_bank(bank_folder)
    dropped, keep, seen, mine = [], [], set(), defaultdict(list)
    for x in items:
        reason = otqa.screen(x)
        if not reason:
            k = (otqa.norm(x["q"]), otqa.norm(x["a"]))
            na = otqa.norm_ans(x["a"])
            ws = otqa.key_words(x["q"]) - set(na.split())
            if k in seen:
                reason = "duplicate in source"
            elif otqa.overlaps(ws, bank.get(na, [])):
                reason = "already in bank"
            elif otqa.overlaps(ws, mine.get(na, [])):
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
            f.write("ref\tsource_category\tsource_difficulty\toriginal_question\tanswer\n")
            for x in keep[n:n + chunk]:
                f.write("\t".join(s.replace("\t", " ").replace("\n", " ")
                                  for s in (x["ref"], x["cat"], x["diff"], x["q"], x["a"])) + "\n")
    with open(os.path.join(work, "prepare_dropped.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ref", "stage", "reason"])
        w.writerows(dropped)
    print(f"{len(items)} source questions, {nbank} bank questions; {len(keep)} facts to rewrite")
    print(Counter(r for _, _, r in dropped).most_common())


def build(work, bank_folder, out, rewrite_files):
    facts = {}
    for f in sorted(os.listdir(work)):
        if f.startswith("facts_") and f.endswith(".tsv"):
            for line in open(os.path.join(work, f), encoding="utf-8").read().splitlines()[1:]:
                ref, cat, diff, q, a = line.split("\t")[:5]
                facts[ref] = dict(cat=cat, diff=diff, q=q, a=a)
    rewrites = {}
    for f in rewrite_files:
        for line in open(f, encoding="utf-8").read().splitlines()[1:]:
            p = (line.split("\t") + [""] * 8)[:8]
            if p[0] in facts:
                rewrites[p[0]] = p
    bank, _ = otqa.load_bank(bank_folder)
    dropped, kept, mine = [], [], defaultdict(list)
    dropped += [(r, "rewrite", "not rewritten") for r in facts if r not in rewrites]
    for ref, (_, keep, q, a, cat, sub, diff, reason) in rewrites.items():
        if keep.strip() != "1":
            dropped.append((ref, "rewrite", reason.strip() or "dropped"))
            continue
        q, a, sub, diff = otqa.tidy(q), a.strip(), sub.strip() or "General", diff.strip()
        fact = facts[ref]
        na = otqa.norm_ans(a)
        why = None
        if cat not in otqa.CATEGORIES:
            why = f"unknown category {cat}"
        elif diff not in BAND.get(fact["diff"], ("1", "2", "3", "4")):
            why = "difficulty outside source band"
        elif not a or len(a) > otqa.MAX_A or not q.endswith("?") or len(q) > otqa.MAX_Q:
            why = "format"
        elif re.search(r"\b(these|the following)\b", q, re.I):
            why = "refers to options"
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
                         difficulty=int(diff), question_type="direct", is_trap="False", source=SOURCE))
    os.makedirs(out, exist_ok=True)
    by_cat = defaultdict(list)
    for r in kept:
        by_cat[r["category"]].append(r)
    cols = ["id", "question", "answer", "wrong1", "category", "sub_category", "difficulty", "question_type",
            "is_trap", "source"]
    for cat, rows in sorted(by_cat.items()):
        name = "otdb_" + re.sub(r"[^a-z0-9]+", "_", cat.lower()).strip("_") + ".csv"
        with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(sorted(rows, key=lambda r: (r["sub_category"], r["difficulty"], r["id"])))
        print(f"{name}: {len(rows)}")
    with open(os.path.join(os.path.dirname(os.path.abspath(out)), "otdb_dropped.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ref", "stage", "reason"])
        w.writerows(sorted(dropped))
    print(f"kept {len(kept)}, dropped {len(dropped)}")
    print(Counter(r for _, s, r in dropped if s == "build").most_common())
    print(Counter(r["difficulty"] for r in kept))


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "prepare":
        prepare(sys.argv[2], sys.argv[3], sys.argv[4])
    elif len(sys.argv) >= 6 and sys.argv[1] == "build":
        build(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
    else:
        sys.exit(__doc__)
