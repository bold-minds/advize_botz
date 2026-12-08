#!/usr/bin/env python3
"""Check humanize-copy's output against its input.

Usage: python3 check-humanized.py <output folder>
  output folder: holds in.md and humanized.md.

Fails:
  - in.md or humanized.md missing, or humanized.md without `## Lines` or `## Questions`;
  - a Lines key from in.md with no row, two rows, or an empty Final or Why; a row for a key not in in.md;
  - a must-stay phrase missing from its line's Final;
  - a number or price in the Current words that appears in no Final;
  - in a Final: a semicolon, a label colon, a phrase repeated on one screen, list items
    opening with the same word, or three sentences on a screen opening the same way.
Prints each FAIL, then `FAILS: <n>` last; exits 1 when n > 0.
"""
import importlib.util
import os
import re
import sys

spec = importlib.util.spec_from_file_location("habits", os.path.join(os.path.dirname(os.path.abspath(__file__)), "habits.py"))
habits = importlib.util.module_from_spec(spec)
spec.loader.exec_module(habits)

NUM = re.compile(r"(?:[A-Z]{2})?\$\d[\d.,]*\d|(?:[A-Z]{2})?\$\d|\d+(?:[.,]\d+)*")


def numbers(words):
    return set(NUM.findall(words))


def check(folder):
    fails = []
    in_md, out_md = os.path.join(folder, "in.md"), os.path.join(folder, "humanized.md")
    for p in (in_md, out_md):
        if not os.path.isfile(p):
            return [f"no {os.path.basename(p)} in {folder}"]
    lines, stay = habits.read_in(in_md)
    if not lines:
        return ["in.md has no `## Lines` rows"]
    with open(out_md, encoding="utf-8") as f:
        text = f.read()
    for head in ("## Lines", "## Questions"):
        if not re.search(rf"^{head}\s*$", text, re.M):
            fails.append(f"humanized.md has no `{head}`")
    rows = [r for r in habits.tables(text).get("Lines", []) if len(r) >= 4]

    by_key = {}
    for r in rows:
        if r[0] in by_key:
            fails.append(f"{r[0]}: two rows")
        by_key[r[0]] = {"current": r[1], "final": r[2], "why": r[3]}
    want = {l["key"]: l for l in lines}
    for k in want:
        if k not in by_key:
            fails.append(f"{k}: no row")
        elif not by_key[k]["final"] or not by_key[k]["why"]:
            fails.append(f"{k}: empty Final or Why")
    for k in by_key:
        if k not in want:
            fails.append(f"{k}: not a key in in.md")

    kept = habits.kept_map(lines, stay)
    for k, phrases in kept.items():
        final = by_key.get(k, {}).get("final", "")
        for p in phrases:
            if p not in final:
                fails.append(f"{k}: must-stay words {p!r} missing from Final")

    finals = " ".join(r["final"] for r in by_key.values())
    have = numbers(finals)
    for l in lines:
        for n in sorted(numbers(l["words"]) - have):
            fails.append(f"{l['key']}: {n!r} is in the current words and in no Final")

    final_rows = [{"key": k, "screen": want[k]["screen"], "words": by_key[k]["final"]} for k in want if k in by_key]
    for kind, key, detail in habits.find(final_rows, kept):
        if kind != "this-time":
            fails.append(f"{key}: {kind}: {detail}")
    return fails


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    fails = check(sys.argv[1])
    for f in fails:
        print(f"FAIL {f}")
    print(f"FAILS: {len(fails)}")
    sys.exit(1 if fails else 0)
