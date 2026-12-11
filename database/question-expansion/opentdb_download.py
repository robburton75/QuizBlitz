#!/usr/bin/env python3
"""Download every verified Open Trivia DB question (opentdb.com, CC BY-SA 4.0) into one JSON file
(text keeps the API's HTML entities; opentdb.py unescapes them).

    python3 opentdb_download.py opentdb_all.json

Re-run the same command if it stops part-way: finished categories are kept in <out>.parts/.
Uses a session token so no question repeats, goes category by category, and waits 5.5 s between calls
(the API allows one call per 5 s per IP). About 120 calls, so roughly 12 minutes.
"""
import json
import os
import sys
import time
import urllib.request

API = "https://opentdb.com"


def get(path):
    for attempt in range(25):
        try:
            req = urllib.request.Request(API + path, headers={"User-Agent": "Mozilla/5.0 (quiz-importer)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
            if data.get("response_code") == 5:  # rate limited
                time.sleep(6 + attempt * 3)
                continue
            return data
        except Exception as e:  # network hiccup
            print("retry", path, e, file=sys.stderr)
            time.sleep(min(6 + attempt * 3, 40))
    raise SystemExit(f"failed: {path}")


def main(out):
    parts = out + ".parts"  # one file per finished category, so a rerun carries on where it stopped
    os.makedirs(parts, exist_ok=True)
    cats = get("/api_category.php")["trivia_categories"]
    tok_file = os.path.join(parts, "token")
    token = open(tok_file).read().strip() if os.path.exists(tok_file) else None
    if not token:
        token = get("/api_token.php?command=request")["token"]
        open(tok_file, "w").write(token)
    allq = []
    for c in cats:
        part = os.path.join(parts, f"{c['id']}.json")
        if os.path.exists(part):
            allq += json.load(open(part, encoding="utf-8"))
            continue
        mine = []
        time.sleep(5.5)
        n = get(f"/api_count.php?category={c['id']}")["category_question_count"]["total_question_count"]
        got = 0
        while got < n:
            amount = min(50, n - got)
            time.sleep(5.5)
            d = get(f"/api.php?amount={amount}&category={c['id']}&token={token}")
            if d["response_code"] in (1, 4):  # fewer left than asked: step down
                if amount == 1:
                    break
                n = got + amount - 1
                continue
            if d["response_code"] != 0:
                print("stop", c["name"], d, file=sys.stderr)
                break
            mine += d["results"]
            got += len(d["results"])
        json.dump(mine, open(part, "w", encoding="utf-8"), ensure_ascii=False)
        allq += mine
        print(f"{c['name']}: {got}", flush=True)
    json.dump(allq, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"total {len(allq)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
