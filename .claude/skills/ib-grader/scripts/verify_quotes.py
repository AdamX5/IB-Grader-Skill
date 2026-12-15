#!/usr/bin/env python3
"""Check that every quotation an examiner used as evidence is really in the essay.

    python3 verify_quotes.py <essay.txt> <council_dir> [--out quotes.json]

An examiner that quotes words the essay does not contain is crediting (or
penalising) something that is not there. This script finds those quotes with
no judgement involved: case, punctuation, accents and line breaks are ignored,
nothing else. A quote with "..." is checked piece by piece, in order.
Evidence starting "ABSENT:" records something missing and is skipped.

Prints JSON {"checked": n, "members": {"<file>": [missing quotes]}} and exits
0 when every quote is found, 3 when any member has a missing quote (re-run
that member once; if it happens again, leave it out of the aggregate).
"""
import glob, json, os, re, sys, unicodedata


def words(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return [w for w in (re.sub(r"[^\w]", "", x) for x in re.split(r"\s+", t.replace("-", " "))) if w]


def found(quote, hay):
    parts = [p for p in re.split(r"\.\.\.|…|\[\.\.\.\]", quote) if words(p)]
    pos = 0
    for p in parts:
        q = " ".join(words(p))
        i = hay.find(q, pos)
        if i < 0:
            return False
        pos = i + len(q)
    return bool(parts)


def main():
    a = sys.argv[1:]
    out = None
    if "--out" in a:
        i = a.index("--out"); out = a[i + 1]; del a[i:i + 2]
    if len(a) != 2:
        sys.exit(__doc__)
    hay = " ".join(words(open(a[0], encoding="utf-8").read()))
    hay = f" {hay} "
    result, checked = {}, 0
    for fp in sorted(glob.glob(os.path.join(a[1], "*.json"))):
        try:
            doc = json.load(open(fp, encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        miss = []
        for c in doc.get("criteria", []):
            for q in c.get("evidence", []):
                if q.strip().upper().startswith("ABSENT:"):
                    continue
                checked += 1
                if not found(q, hay):
                    miss.append({"criterion": c.get("id"), "quote": q})
        if miss:
            result[os.path.basename(fp)] = miss
    r = {"checked": checked, "members": result}
    s = json.dumps(r, indent=1, ensure_ascii=False)
    if out:
        open(out, "w", encoding="utf-8").write(s)
    print(s)
    sys.exit(3 if result else 0)


if __name__ == "__main__":
    main()
