#!/usr/bin/env python3
"""Counts every number of this page again, apart from the program that drew the card: plain text lines, whole numbers of a ten-thousandth, no shared code.

    python3 -IB build/count.py --check

Compares with tables/numbers.tsv and looks whether the page and the card's text give each number as shown. The last line is "count: PASS"."""
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

F = Path(__file__).resolve().parent.parent
S = json.loads((F / "build/claim.json").read_text(encoding="utf-8"))
wrong, tables, done = [], {}, {}


def load(name):
    if name not in tables:
        head, *body = [line.split("\t") for line in (F / "tables" / (name + ".tsv")).read_text(encoding="utf-8").rstrip("\n").split("\n")]
        if any(len(b) != len(head) for b in body):
            raise SystemExit(f"count: FAIL a row of {name}.tsv has another number of columns")
        tables[name] = (head, body)
    return tables[name]


def keeps(cell, want):
    if type(want) is str:
        return cell == want
    if type(want) is list:
        return any(cell == w for w in want)
    tests = {"from": lambda w: not cell < w, "to": lambda w: not cell[:len(w)] > w, "has": lambda w: re.search(re.escape(w), cell, re.I) is not None,
             "has not": lambda w: re.search(re.escape(w), cell, re.I) is None, "not": lambda w: cell != w if type(w) is str else all(cell != x for x in w)}
    return all(tests[k](w) for k, w in want.items())


def count(name):
    if name in done:
        return done[name]
    n = S["numbers"][name]
    for way in ("plus", "less", "share", "times"):
        if way in n:
            a, *rest = [count(x) for x in n[way]]
            done[name] = {"plus": lambda: a + sum(rest), "less": lambda: a - sum(rest), "share": lambda: 100 * a / rest[0], "times": lambda: a / rest[0]}[way]()
            return done[name]
    head, body = load(n["table"])
    for column, want in n.get("where", {}).items():
        i = head.index(column)
        body = [b for b in body if keeps(b[i], want)]
    if "first" in n or "last" in n:
        years = sorted(int(b[head.index(n.get("first") or n["last"])][:4]) for b in body)
        done[name] = Fraction(years[0] if "first" in n else years[-1])
    elif n.get("count") == "rows":
        done[name] = Fraction(len(body))
    elif "count" in n:
        i = head.index(n["count"])
        done[name] = Fraction(len(sorted(set(b[i] for b in body))))
    else:
        [(way, column)] = [(w, n[w]) for w in ("add", "largest", "smallest") if w in n]
        cells = [Fraction(b[head.index(column)]) for b in body]
        done[name] = {"add": sum, "largest": max, "smallest": min}[way](cells) + Fraction(0)
    return done[name]


def show(v, form, down):
    if form == "year":
        return str(int(v))
    unit = 10**6 if "million" in form else 10**9 if "billion" in form else 1
    digits = len(re.search(r"0?(?:\.(0+))?", form.strip("$£€ ")).group(1) or "")
    v, scale = v / unit, 10**digits
    whole = abs(v) * scale
    whole = int(whole) if down else int(whole + Fraction(1, 2))
    text = f"{whole // scale:,}" + (f".{whole % scale:0{digits}d}" if digits else "")
    return ("-" if v < 0 and whole else "") + "".join(c for c in form if c in "$£€") + text + (" million" if "million" in form else " billion" if "billion" in form else "%" if "%" in form else "")


for name in S["numbers"]:
    count(name)
listed = {r[0]: r for r in load("numbers")[1]}
if list(listed) != list(S["numbers"]):
    wrong.append("tables/numbers.tsv lists other numbers")
page = {n: (F / n).read_text(encoding="utf-8") for n in ("README.md", "ALT.txt", "LIMITS.md")}
used = lambda *texts: {m for t in texts for m in re.findall(r"\{([a-z][a-z0-9_]*)\}", json.dumps(t, ensure_ascii=False))}
card, words = S["card"], S["page"]
for name, n in S["numbers"].items():
    said = show(done[name], n["show"], n.get("down", False))
    if name in listed and (listed[name][1] != said or abs(Fraction(listed[name][2]) - done[name]) > Fraction(1, 10**4)):
        wrong.append(f"{name}: {said} here, {listed[name][1]} in tables/numbers.tsv")
    places = {"README.md": name in used(S["finding"], words["text"], words["picture"], words["not_shown"], words["tables"], words["table"].get("lines", "")), "LIMITS.md": name in used(words["limits"]),
              "ALT.txt": name in used(card) or name in [b["number"] for b in card["big"] + card.get("columns", [])]}
    for file, there in places.items():
        if there and said not in page[file]:
            wrong.append(f"{file} lacks {said} ({name})")
for a, sign, b in S.get("holds", []):
    x, y = (done[v] if v in done else Fraction(str(v)) for v in (a, b))
    if not {">": x > y, "<": x < y, "=": x == y}[sign]:
        wrong.append(f"does not hold: {a} {sign} {b}")
if "--check" not in sys.argv:
    for name, n in S["numbers"].items():
        print(name, show(done[name], n["show"], n.get("down", False)), float(done[name]), sep="\t")
print("count: PASS" if not wrong else "count: FAIL " + "; ".join(wrong))
sys.exit(bool(wrong))
