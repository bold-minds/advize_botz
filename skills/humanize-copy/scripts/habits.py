#!/usr/bin/env python3
"""Find the mechanical habits that make copy read machine-written.

Usage: python3 habits.py <in.md>
  in.md: humanize-copy's input file, with `## Lines` and `## Must stay` tables.

Prints one line per finding on the current words, then `HABITS: <n>`.
The detectors are shared with check-humanized.py.
"""
import re
import sys
from collections import defaultdict

STOP = {"a", "an", "the", "and", "or", "to", "of", "in", "on", "for", "it", "is"}


def split_row(line):
    cells = re.split(r"(?<!\\)\|", line.strip())
    return [c.strip().replace("\\|", "|") for c in cells[1:-1]]


def tables(text):
    """Map each `## ` section to its table rows, header and rule rows dropped."""
    out, name = defaultdict(list), None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            name = m.group(1)
            continue
        if name and line.strip().startswith("|"):
            row = split_row(line)
            if not row or all(re.fullmatch(r":?-{2,}:?", c) for c in row):
                continue
            out[name].append(row)
    for name in out:
        out[name] = out[name][1:]  # drop the header row
    return out


def read_in(path):
    with open(path, encoding="utf-8") as f:
        t = tables(f.read())
    lines = [{"key": r[0], "screen": r[1], "words": r[2]} for r in t.get("Lines", []) if len(r) >= 3]
    stay = [{"key": r[0], "screen": r[1], "words": r[2]} for r in t.get("Must stay", []) if len(r) >= 3]
    return lines, stay


def strip_kept(words, kept):
    """Drop must-stay words and quoted words, which the rules don't apply to."""
    for k in kept:
        words = words.replace(k, " ")
    return re.sub(r"“[^”]*”|\"[^\"]*\"", " ", words)


def sentences(words):
    return [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\s+/\s+", words) if s.strip()]


def tokens(words):
    return re.findall(r"[a-z0-9']+", words.lower().replace("’", "'"))


def find(rows, kept_by_key):
    """rows: dicts with key, screen, words. Returns (kind, key, detail) findings."""
    found = []
    clean = {r["key"]: strip_kept(r["words"], kept_by_key.get(r["key"], [])) for r in rows}
    for r in rows:
        w = clean[r["key"]]
        if ";" in w:
            found.append(("semicolon", r["key"], "a semicolon"))
        for s in sentences(w):
            if re.match(r"^[^:]{1,40}:(\s|$)", s) and not re.match(r"^\d", s):
                found.append(("label-colon", r["key"], f"label {s.split(':')[0]!r}:"))
        if re.search(r"\bthis time\b", w, re.I):
            found.append(("this-time", r["key"], "\"this time\""))

    by_screen = defaultdict(list)
    for r in rows:
        by_screen[r["screen"]].append(r)
    for screen, rs in by_screen.items():
        seen = defaultdict(set)
        for r in rs:
            t = tokens(clean[r["key"]])
            for i in range(len(t) - 4):
                seen[" ".join(t[i:i + 5])].add(r["key"])
        for gram, keys in seen.items():
            if len(keys) > 1:
                found.append(("repeated-phrase", ", ".join(sorted(keys)), f"{gram!r} on {screen}"))
        opens = defaultdict(list)
        for r in rs:
            for s in sentences(clean[r["key"]]):
                t = tokens(s)
                if len(t) >= 3:
                    opens[" ".join(t[:2])].append(r["key"])
        for o, keys in opens.items():
            if len(keys) >= 3:
                found.append(("same-opening", ", ".join(sorted(set(keys))), f"{len(keys)} sentences open {o!r} on {screen}"))

    families = defaultdict(list)
    for r in rows:
        m = re.match(r"^(.*)\[\d+\]", r["key"])
        if m:
            families[m.group(1)].append(r)
    for fam, rs in families.items():
        if len(rs) < 2:
            continue
        parts = [[p for p in re.split(r"\s+/\s+", clean[r["key"]])] for r in rs]
        for i in range(max(len(p) for p in parts)):
            firsts = defaultdict(list)
            for r, p in zip(rs, parts):
                t = tokens(p[i]) if i < len(p) else []
                if t:
                    firsts[t[0]].append(r["key"])
            for word, keys in firsts.items():
                if len(keys) > 1:
                    found.append(("same-first-word", ", ".join(keys), f"part {i + 1} opens {word!r} in {fam}"))
    return found


def kept_map(rows, stay):
    keys = {r["key"] for r in rows}
    m = defaultdict(list)
    for s in stay:
        if s["key"] in keys:
            m[s["key"]].append(s["words"])
    return m


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    lines, stay = read_in(sys.argv[1])
    found = find(lines, kept_map(lines, stay))
    for kind, key, detail in found:
        print(f"{kind}\t{key}\t{detail}")
    we = sum(1 for r in lines if re.match(r"^\W*we\b", r["words"], re.I))
    if lines:
        print(f"we-share\t-\t{we} of {len(lines)} lines open with \"we\"")
    print(f"HABITS: {len(found)}")
