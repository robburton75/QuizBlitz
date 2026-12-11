#!/usr/bin/env python3
"""Convert the Mintaka dataset into QuizBlitz import CSVs.

Mintaka (Amazon Science, CC BY 4.0): https://github.com/amazon-science/mintaka
Sen, Aji & Saffari (2022), "Mintaka: A Complex, Natural, and Multilingual Dataset for
End-to-End Question Answering", COLING 2022.

Usage:
    python3 mintaka.py <mintaka/data folder> <output folder>

Writes one CSV per QuizBlitz category in the standard import layout
(id, question, answer, wrong1, category, sub_category, difficulty, question_type, is_trap, source)
plus mintaka_dropped.csv listing every question left out and why.

What is kept and changed:
- Only single, short answers a video can show (a name, a title, a year/date, a small number).
  Yes/no, count, "which one did NOT ...", multi-answer and "same / before / after" questions are dropped.
- Time-sensitive questions are dropped (current / latest / most wins so far / population / ages of living
  people...). Mintaka was written in 2021, so anything that can change since then is left out.
- Comparative questions ("Who is older, A or B?") keep the other person/thing as a wrong answer.
- Wording is Mintaka's own (crowd-written), tidied: spacing, capital letter, final "?", obvious typos.
- Difficulty is estimated from the question type and how well known the answer is (Wikidata id).
- Every row's `source` column credits Mintaka (CC BY 4.0), as the licence requires.
"""
import csv
import json
import os
import re
import sys
from collections import Counter

SOURCE = "Mintaka (Amazon Science), CC BY 4.0, github.com/amazon-science/mintaka"

CATEGORY = {
    "geography": "Geography",
    "history": "History",
    "politics": "History",
    "movies": "Film",
    "music": "Music",
    "books": "Literature",
    "sports": "Sport",
    "videogames": "Entertainment",
}
FILE = {
    "Geography": "mintaka_geography.csv",
    "History": "mintaka_history.csv",
    "Film": "mintaka_film.csv",
    "Music": "mintaka_music.csv",
    "Literature": "mintaka_literature.csv",
    "Sport": "mintaka_sport.csv",
    "Entertainment": "mintaka_video_games.csv",
}

# Sub-categories: first matching rule wins, then the category's default. Names reuse the bank's
# existing sub-categories where one fits.
SUB_RULES = {
    "geography": [
        (r"\b(mountains?|mount|peaks?|volcano(es)?|everest|summit)\b", "Mountains"),
        (r"\b(rivers?|waterfalls?|falls)\b", "Rivers"),
        (r"\b(lakes?)\b", "Lakes"),
        (r"\b(islands?|archipelago)\b", "Islands"),
        (r"\b(oceans?|seas?|gulf|bay|strait)\b", "Oceans & Seas"),
        (r"\b(deserts?)\b", "Deserts"),
        (r"\b(states?|u\.?s\.?a?|united states|america's)\b", "US States"),
        (r"\b(capital|cit(y|ies)|towns?)\b", "Cities"),
        (r"\b(continents?|africa|asia|europe|south america|north america|oceania|antarctica)\b", "Continents"),
        (r"\b(landmarks?|tower|bridge|monument|statue|park|canyon|wonder)\b", "Landmarks"),
        (r"\b(countr(y|ies)|nations?|border)\b", "Countries"),
    ],
    "history": [
        (r"\b(presidents?|white house)\b", "US Presidents"),
        (r"\b(prime ministers?)\b", "UK Prime Ministers"),
        (r"\b(kings?|queens?|monarchs?|tsars?|czars?|emperors?|empress|pharaohs?|dynast(y|ies)|reign(ed)?|throne)\b", "Monarchs & Rulers"),
        (r"\b(wars?|battles?|army|armies|invasion|invaded|military|soldiers?|generals?)\b", "Wars & Battles"),
        (r"\b(invent(ed|or|ion)?|discover(ed|y)|first person|first man|first woman)\b", "Inventions & Discoveries"),
        (r"\b(ancient|rome|roman|greece|greek|egypt(ian)?|b\.?c\.?)\b", "Ancient History"),
    ],
    "politics": [
        (r"\b(presidents?|white house)\b", "US Presidents"),
        (r"\b(prime ministers?)\b", "UK Prime Ministers"),
    ],
    "sports": [
        (r"\b(nfl|super ?bowl|quarterback|touchdowns?)\b", "American Football"),
        (r"\b(nba|basketball)\b", "Basketball"),
        (r"\b(mlb|baseball|world series|home runs?)\b", "Baseball"),
        (r"\b(nhl|hockey|stanley cup)\b", "Ice Hockey"),
        (r"\b(world cup|fifa|premier league|soccer|football|la liga|serie a|bundesliga|champions league|uefa)\b", "Football"),
        (r"\b(tennis|wimbledon|grand slam|us open|french open|australian open)\b", "Tennis"),
        (r"\b(golf|masters|pga)\b", "Golf"),
        (r"\b(formula (one|1)|f1|grand prix|nascar|indy|racing driver|daytona)\b", "Motorsport"),
        (r"\b(olympics?|olympic)\b", "Olympics"),
        (r"\b(boxing|boxer|heavyweight|ufc|wrestl\w*)\b", "Boxing & Combat Sports"),
        (r"\b(cricket)\b", "Cricket"),
        (r"\b(rugby)\b", "Rugby"),
        (r"\b(tour de france|cycling|cyclist)\b", "Cycling"),
        (r"\b(kentucky derby|horse|jockey|triple crown)\b", "Horse Racing"),
    ],
    "movies": [
        (r"\b(oscars?|academy awards?|golden globes?|nominated|award)\b", "Oscars"),
        (r"\b(directed|director)\b", "Directors"),
        (r"\b(play(ed|s)?|actor|actress|star(red|s)?|cast|role|portray(ed)?|voice[ds]?)\b", "Actors & Roles"),
        (r"\b(what year|when was|released|came out)\b", "Release Years"),
    ],
    "music": [
        (r"\b(albums?|records?|ep)\b", "Albums"),
        (r"\b(bands?|members?|drummer|guitarist|bassist|singer of|lead singer|group)\b", "Bands & Members"),
        (r"\b(grammys?|awards?)\b", "Music Awards"),
        (r"\b(songs?|singles?|sang|sings|hit|track|lyrics?)\b", "Songs & Artists"),
    ],
    "books": [
        (r"\b(characters?|protagonist|antagonist|villain|hero|heroine|named)\b", "Characters"),
        (r"\b(plays?|playwright|shakespeare)\b", "Plays"),
        (r"\b(poems?|poetry|poets?)\b", "Poetry"),
        (r"\b(wrote|written|author|writer|novelist|pen name|pseudonym)\b", "Books & Authors"),
    ],
    "videogames": [],
}
SUB_DEFAULT = {
    "geography": "World Geography",
    "history": "History Trivia",
    "politics": "Politics & Leaders",
    "movies": "Film Trivia",
    "music": "Music Facts",
    "books": "Literary Facts",
    "sports": "Other Sports",
    "videogames": "Video Games",
}

# ------------------------------------------------------------------------------------------------
# Filters
# ------------------------------------------------------------------------------------------------

# Anything whose answer can change after 2021 (when Mintaka was written).
TIME_WORDS = re.compile(
    r"\b(current(ly)?|now|nowadays|today|present(ly)?|still|so far|to date|as of|latest|newest|most recent|"
    r"recent(ly)?|upcoming|next|this (year|season|decade)|last (year|season)|alive|living|incumbent|reigning|"
    r"defending|active|population|populous|net worth|richest|highest[- ]paid|salary|followers|subscribers|"
    r"streams|views|box office|highest[- ]grossing|grossing|best[- ]selling|sold|sales|copies|ranked|ranking|"
    r"how old is|age is|is (he|she) married|married to|dating|girlfriend|boyfriend|husband|wife of|"
    r"coach(es|ed)?|manager|owns|owner|plays for|play for|signed|contract|captain|"
    r"201[89]|202\d|covid|pandemic|tallest building|skyscrapers?|"
    r"(what|which) (arena|stadium|ballpark)|home (arena|stadium|ground))\b",
    re.I,
)
# Cumulative records (most wins, more albums...) change over time outside history and geography.
CUMULATIVE = re.compile(
    r"\b(most|more|fewest|fewer|least|record|all[- ]time|ever|career|longest[- ]running|longest[- ]serving|"
    r"first[- ]ever)\b",
    re.I,
)
LAST_WORD = re.compile(r"\b(last|final)\b", re.I)
STABLE_CATS = {"geography", "history"}

DROP_TYPES = {"yesno", "count", "difference"}  # "difference" = "Which ... did NOT ...", awkward on a video
MAX_Q, MAX_A = 180, 40

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]


def tidy_question(q):
    q = q.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    q = re.sub(r"\s+", " ", q).strip()
    q = re.sub(r"\s+([?,.!])", r"\1", q)
    q = re.sub(r"[.!?]*\s*$", "", q).strip() + "?"
    q = re.sub(r"\?{2,}", "?", q)
    # common slips in the crowd-written text
    fixes = [
        (r"\bit's\b(?= (own|first|second|third|capital|name|largest|highest|longest|population|first|main|national|official))", "its"),
        (r"\bwhos\b", "who's"),
        (r"\bwho's\b(?= (book|album|song|film|movie|novel|team|band))", "whose"),
        (r"\bwhat is the name of\b", "what is the name of"),
        (r"\b(was|is) (\w+ )?\1\b", r"\1 \2"),  # "When was Roblox was launched"
        (r"\bi\b", "I"),
        (r"\bu\.s\.(?= )", "U.S."),
    ]
    for pat, rep in fixes:
        q = re.sub(pat, rep, q)
    q = re.sub(r"\s+", " ", q).strip()
    q = re.sub(r"\s+\?", "?", q)
    return q[0].upper() + q[1:]


def fmt_date(s, q):
    m = re.fullmatch(r"(-?\d{1,4})(?:-(\d{2})(?:-(\d{2}))?)?", str(s).strip())
    if not m:
        return None
    y, mo, d = m.groups()
    if y.startswith("-"):
        return None
    year = str(int(y))
    if mo and not 1 <= int(mo) <= 12 or d and not 1 <= int(d) <= 31:
        return None
    if re.search(r"\b(what|which|in what) year\b|\byear\b", q, re.I) or not mo:
        return year
    if mo and d:
        return f"{int(d)} {MONTHS[int(mo) - 1]} {year}"
    return f"{MONTHS[int(mo) - 1]} {year}"


def qnum(name):
    m = re.fullmatch(r"Q(\d+)", str(name or ""))
    return int(m.group(1)) if m else None


def entity_label(e):
    lab = (e.get("label") or {}).get("en") if isinstance(e, dict) else None
    return lab


def pick_answer(x):
    """Returns (answer text, wikidata number or None) or (None, reason)."""
    a = x["answer"]
    t = a["answerType"]
    vals = a.get("answer") or []
    mention = (a.get("mention") or "").strip()
    if t == "boolean":
        return None, "yes/no answer"
    if len(vals) != 1:
        return None, "no answer" if not vals else "several answers"
    v = vals[0]
    if t == "entity":
        lab = entity_label(v)
        ans = lab or mention
        # prefer the crowd answer when the Wikidata label is long-winded and the mention is part of it
        if lab and mention and len(lab) > MAX_A and len(mention) <= MAX_A:
            ans = mention
        return (ans, qnum(v.get("name"))) if ans else (None, "no answer text")
    if t == "date":
        d = fmt_date(v, x["question"])
        return (d, None) if d else (None, "unreadable date")
    if t == "numerical":
        if isinstance(v, bool) or not isinstance(v, (int, float)) or isinstance(v, float) and not v.is_integer():
            return None, "number with units or decimals"
        n = int(v)
        if n < 0 or n > 10000:
            return None, "number out of range"
        return (f"{n:,}" if n >= 10000 else str(n)), None
    if t == "string":
        if v.strip().lower() in {"same", "before", "after", "yes", "no", "neither", "both", "equal"}:
            return None, "same/before/after answer"
        return v.strip(), None
    return None, f"answer type {t}"


def other_option(x, ans):
    """For 'Which is older, A or B?' questions: the entity that is not the answer."""
    ents = [e for e in x.get("questionEntity") or [] if e.get("entityType") == "entity"]
    labs = []
    for e in ents:
        lab = e.get("label") or e.get("mention")
        if lab and lab not in labs:
            labs.append(lab)
    others = [l for l in labs if norm(l) != norm(ans)]
    if len(labs) == 2 and len(others) == 1 and len(others[0]) <= MAX_A:
        return others[0]
    return None


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("the ", ""))


def difficulty(x, qn, q):
    base = {"generic": 2, "comparative": 2, "superlative": 2, "ordinal": 3, "intersection": 3,
            "multihop": 3, "difference": 3}[x["complexityType"]]
    if x["complexityType"] == "ordinal" and re.search(r"\bfirst\b", q, re.I):
        base = 2
    # Wikidata ids roughly follow how early (and so how prominent) an item was added
    if qn is not None:
        if qn < 5000:
            base -= 1
        elif qn > 20_000_000:
            base += 1
    return max(1, min(4, base))


def sub_category(cat, q):
    for pat, sub in SUB_RULES.get(cat, []):
        if re.search(pat, q, re.I):
            return sub
    return SUB_DEFAULT[cat]


def convert(x):
    """Returns (row dict, None) or (None, reason)."""
    cat, ct = x["category"], x["complexityType"]
    if ct in DROP_TYPES:
        return None, f"{ct} question"
    q = tidy_question(x["question"])
    ans, qn = pick_answer(x)
    if ans is None:
        return None, qn
    ans = re.sub(r"\s+", " ", ans).strip()
    if ans == ans.lower() and ans[:1].isalpha():
        ans = ans[0].upper() + ans[1:]
    if len(re.sub(r"[^A-Za-z0-9]", "", ans)) < 1:
        return None, "answer has no letters or digits"
    if len(ans) > MAX_A:
        return None, "answer too long for the video"
    if len(q) > MAX_Q:
        return None, "question too long for the video"
    if len(q) < 15:
        return None, "question too short"
    if TIME_WORDS.search(q):
        return None, "time-sensitive"
    if cat not in STABLE_CATS and CUMULATIVE.search(q):
        return None, "time-sensitive record"
    if cat not in STABLE_CATS and LAST_WORD.search(q):
        return None, "time-sensitive (last/final)"
    if cat not in STABLE_CATS and ct == "superlative":
        return None, "time-sensitive record"
    if re.match(r"how many\b.*\b(are|is|has|have|does|do)\b", q, re.I):
        return None, "time-sensitive count"
    if re.search(r"\b(how old|age)\b", q, re.I) and not re.search(r"\b(when|at the time|died|death|was)\b", q, re.I):
        return None, "time-sensitive age"
    wrong = ""
    if ct == "comparative":
        wrong = other_option(x, ans) or ""
        if not wrong:
            return None, "comparison without a clear other option"
    elif norm(ans) and len(norm(ans)) > 3 and norm(ans) in norm(q):
        return None, "answer given away in the question"
    return {
        "id": f"mintaka-{x['id']}",
        "question": q,
        "answer": ans,
        "wrong1": wrong,
        "category": CATEGORY[cat],
        "sub_category": sub_category(cat, q),
        "difficulty": difficulty(x, qn, q),
        "question_type": "comparison" if ct == "comparative" else "direct",
        "is_trap": "False",
        "source": SOURCE,
    }, None


def main(src, out):
    data = []
    for split in ("train", "dev", "test"):
        with open(os.path.join(src, f"mintaka_{split}.json"), encoding="utf-8") as f:
            data += json.load(f)
    os.makedirs(out, exist_ok=True)
    rows, dropped, seen = {}, [], set()
    for x in data:
        r, why = convert(x)
        if r:
            key = (norm(r["question"]), norm(r["answer"]))
            if key in seen:
                r, why = None, "duplicate inside Mintaka"
            else:
                seen.add(key)
        if r:
            rows.setdefault(r["category"], []).append(r)
        else:
            dropped.append({"id": x["id"], "category": x["category"], "question": x["question"], "reason": why})
    header = ["id", "question", "answer", "wrong1", "category", "sub_category", "difficulty", "question_type",
              "is_trap", "source"]
    for cat, rs in sorted(rows.items()):
        with open(os.path.join(out, FILE[cat]), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=header)
            w.writeheader()
            w.writerows(rs)
    with open(os.path.join(out, "mintaka_dropped.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "category", "question", "reason"])
        w.writeheader()
        w.writerows(dropped)
    kept = sum(len(v) for v in rows.values())
    print(f"{len(data)} Mintaka questions: {kept} kept, {len(dropped)} left out")
    for cat, rs in sorted(rows.items()):
        print(f"  {FILE[cat]:28} {len(rs):5}  difficulty {dict(sorted(Counter(r['difficulty'] for r in rs).items()))}")
    print("Left out:")
    for why, n in Counter(d["reason"] for d in dropped).most_common():
        print(f"  {n:5}  {why}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
