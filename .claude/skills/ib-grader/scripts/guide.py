#!/usr/bin/env python3
"""Read an official IB guide, and check a criteria file against it.

    python3 guide.py inspect <guide.pdf>                 what the guide is, and where its criteria are
    python3 guide.py text <guide.pdf> <first>-<last>     the text of some pages (1-based, inclusive)
    python3 guide.py verify <criteria.md> <guide.pdf>    every quoted descriptor must be in the guide word for word
    python3 guide.py session <first_assessment> <exam session, e.g. "May 2028"> [--last <year>]

inspect prints JSON: title, subject line, first assessment year, whether the file looks like an
official IB publication (author metadata and copyright line), its page count, and every
"Criterion X: name" heading with its page, grouped under the nearest component heading found
above it ("Higher level essay", "Extended essay", "Reflective project" ...).

verify reads every row of every "| Marks | Descriptor |" table and every "- " guiding question
under a "## Criterion" heading, and checks each appears in the guide's text (whitespace, quote
marks and dashes normalised; nothing else). Exit code 0 when all match, 3 when any do not.

session decides whether a guide fits the student's exam session: exit 0 and "ok", or exit 4 and
the reason. IB guides name their first assessment year; the last is often unknown until a new
guide replaces it, so a guide much older than the session is reported as possibly replaced.

Needs PyMuPDF (pip install pymupdf).
"""
import json, re, sys, unicodedata

try:
    import pymupdf
except ImportError:
    sys.exit("Missing a library. Run: pip install pymupdf")

# A subject guide is normally reviewed on a seven-year cycle. Past this many years from its first
# assessment, ask the student to confirm no newer guide exists.
REVIEW_YEARS = 7
COMPONENT_WORDS = r"(essay|internal assessment|individual oral|exploration|investigation|project|paper \d|reflective project|exhibition|portfolio|dossier|report)"


def norm(t):
    t = unicodedata.normalize("NFKC", t)
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = re.sub(r"[‐-―−]", "-", t)
    return re.sub(r"\s+", " ", t).strip()


def page_texts(doc):
    out = []
    for p in doc:
        t = p.get_text()
        t = re.sub(r"\n(External|Internal) assessment\n\d+\n[^\n]*guide\n", "\n", t)   # running footer
        out.append(t)
    return out


def inspect(path):
    doc = pymupdf.open(path)
    md = doc.metadata or {}
    texts = page_texts(doc)
    head = " ".join(texts[:3])
    first = None
    for src in (md.get("subject") or "", head):
        m = re.search(r"[Ff]irst (?:assessment|examinations?)\s*:?\s*(\d{4})", src)
        if m:
            first = int(m.group(1)); break
    official = ("International Baccalaureate" in (md.get("author") or "")) or bool(
        re.search(r"International Baccalaureate Organization|©\s*International Baccalaureate", " ".join(texts[:4])))
    found, component = [], None
    for i, t in enumerate(texts):
        for line in t.split("\n"):
            s = line.strip()
            if 3 < len(s) < 60 and re.fullmatch(r"[A-Z][A-Za-z0-9 ,:&()'-]*", s) and re.search(COMPONENT_WORDS, s, re.I) \
                    and not re.match(r"(criterion|hl |sl |the |a |an |in |for |of )", s, re.I) and len(s.split()) >= 2:
                component = s
            m = re.match(r"Criterion ([A-Z]\d?):\s*(.+?)\s*$", s)
            if m:
                found.append({"page": i + 1, "id": m.group(1), "name": m.group(2), "under": component})
    return {"file": path, "title": md.get("title") or texts[0].split("\n")[0].strip(), "subject_line": md.get("subject"),
            "first_assessment": first, "official_ib": official, "pages": len(doc), "criteria_headings": found}


def table_rows(md_text):
    """Descriptor cells and guiding questions from a criteria file."""
    rows, in_crit = [], False
    for line in md_text.split("\n"):
        if line.startswith("## "):
            in_crit = line.startswith("## Criterion")
            continue
        if not in_crit:
            continue
        m = re.match(r"\|\s*([0-9][0-9–\-]*)\s*\|\s*(.+?)\s*\|\s*$", line)
        if m:
            rows.append(("descriptor " + m.group(1), m.group(2)))
        elif line.startswith("- "):
            rows.append(("question", line[2:]))
    return rows


def verify(criteria_path, guide_path):
    doc = pymupdf.open(guide_path)
    hay = norm(" ".join(page_texts(doc)))
    md_text = open(criteria_path, encoding="utf-8").read()
    rows = table_rows(md_text)
    if not rows:
        return {"checked": 0, "missing": [], "note": "no descriptor tables or guiding questions found"}
    missing = [{"what": k, "text": v[:120]} for k, v in rows if norm(v.replace("\\|", "|")) not in hay]
    return {"checked": len(rows), "missing": missing}


def session_fit(first, session, last=None):
    m = re.search(r"(\d{4})", session or "")
    if not m:
        return False, "No exam session given. Ask for it (e.g. May 2028)."
    year = int(m.group(1))
    if first and year < first:
        return False, f"This guide starts with {first} exams; the student sits exams in {year}. They need the guide before this one."
    if last and year > last:
        return False, f"This guide ends with {last} exams; the student sits exams in {year}. They need the newer guide."
    if first and year - first >= REVIEW_YEARS:
        return False, (f"This guide is for exams from {first}. Guides are usually replaced about every {REVIEW_YEARS} years, "
                       f"so for {year} there may be a newer one. Ask the student to confirm it is still current.")
    return True, "ok"


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "inspect" and len(a) == 2:
        print(json.dumps(inspect(a[1]), indent=1, ensure_ascii=False))
    elif a[0] == "text" and len(a) == 3:
        f, l = (int(x) for x in a[2].split("-"))
        doc = pymupdf.open(a[1])
        for i in range(f - 1, min(l, len(doc))):
            print(f"=== page {i + 1}\n{doc[i].get_text()}")
    elif a[0] == "verify" and len(a) == 3:
        r = verify(a[1], a[2])
        print(json.dumps(r, indent=1, ensure_ascii=False))
        sys.exit(3 if r["missing"] or not r["checked"] else 0)
    elif a[0] == "session" and len(a) >= 3:
        last = int(a[a.index("--last") + 1]) if "--last" in a else None
        ok, why = session_fit(int(a[1]) if a[1].isdigit() else None, a[2], last)
        print(why)
        sys.exit(0 if ok else 4)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
