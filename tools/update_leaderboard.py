#!/usr/bin/env python3
"""Update the leaderboards in data.json from an Infinite Campus grades export.

Usage:
    python3 tools/update_leaderboard.py "Grades Report.csv"

Reads tools/leaderboard-config.json to decide which sections go in which period
(every teacher listed in the export counts), takes the top N per period (initials only), and
rewrites the "leaderboards" part of data.json. Nothing else in data.json changes.
The CSV itself should never be committed: it has full names and student numbers.
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "tools" / "leaderboard-config.json").read_text())
DATA = ROOT / "data.json"


def grade_column(header):
    # The term column looks like "S1 (08/03/2026 - 12/18/2026)"; take the first column
    # that starts with a term code and a date range.
    for col in header:
        if col and col[:1] in "SQT" and "(" in col and "/" in col:
            return col
    sys.exit("Couldn't find the grade column (expected something like 'S1 (08/03/2026 - 12/18/2026)').")


def initials(first, last):
    first, last = first.strip(), last.strip()
    return f"{first[:1].upper()}. {last[:1].upper()}."


def main(csv_path):
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        col = grade_column(reader.fieldnames)
        rows = list(reader)

    section_to_period = {}
    for p in CONFIG["periods"]:
        for s in p["sections"]:
            section_to_period[s] = p["label"]

    students = defaultdict(list)
    skipped = defaultdict(int)
    for r in rows:
        section = r["Course"].split()[0]
        raw = (r.get(col) or "").strip().rstrip("%")
        try:
            score = float(raw)
        except ValueError:
            continue  # blank or non-numeric grade
        if section not in section_to_period:
            skipped[section] += 1
            continue
        students[section_to_period[section]].append({
            "first": r["Student First Name and Middle Initial"],
            "last": r["Student Last Name"],
            "score": score,
        })

    top_n = CONFIG["topN"]
    boards = []
    for p in CONFIG["periods"]:
        # Highest score first. Ties are broken alphabetically by last name so the
        # order is stable week to week; grades are never written to data.json.
        group = sorted(students.get(p["label"], []),
                       key=lambda s: (-s["score"], s["last"].strip().lower(), s["first"].strip().lower()))
        group = group[:top_n]
        out = [{"rank": i + 1, "name": initials(s["first"], s["last"])} for i, s in enumerate(group)]
        # If two people in the same list share initials, lengthen the last-name part
        # just enough to tell them apart (e.g. "C. And." and "C. Ana.").
        for n in range(2, 12):
            names = [o["name"] for o in out]
            dupes = {x for x in names if names.count(x) > 1}
            if not dupes:
                break
            for o, s in zip(out, group):
                if o["name"] in dupes:
                    o["name"] = f"{s['first'].strip()[:1].upper()}. {s['last'].strip()[:n].title()}."
        boards.append({"period": p["label"], "students": out})

    data = json.loads(DATA.read_text())
    data["leaderboards"] = boards
    DATA.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

    for b in boards:
        print(f"{b['period']}: " + ", ".join(f"#{s['rank']} {s['name']}" for s in b["students"]))
    for section, n in skipped.items():
        print(f"Left out {section} ({n} students): not listed in leaderboard-config.json")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
