#!/usr/bin/env python3
"""Make a copy of the essay with the report's annotations as real PDF comments.

    python3 annotate_pdf.py <essay.pdf|.docx|.doc|.odt|.rtf|.txt|.md> <report.json> <out.pdf> [--embed report.html]

report.json holds the report's "criteria" ([{"id", "name"}, ...]) and "annotations"
([{"id", "c", "type", "page", "quote", "text"}, ...]), the same fields the HTML report uses.

Each annotation becomes a highlight over its quote, coloured by type (strength, suggestion, weakness,
question), with the comment attached: any PDF reader shows it on hover or click and lists it in its
comments panel, and the student can reply to it or delete it there. Comments are numbered as in the
report (criterion number, then order: 1.1, 1.2, 2.1 ...).

Quotes are found the same way the report finds them: by matching words with case, punctuation and
accents ignored, on the annotation's own page first, then on any page. A quote that is not found is
reported on stderr and left out; it is never guessed.

With --embed, the PDF is also written into the report (base64, in <script id="pdf-data">) so that
"Download PDF with annotations" in the report's More menu saves it. Without it, the menu item asks
the student to request the PDF from Claude instead.

Needs PyMuPDF (pip install pymupdf) and, for Word-type files, LibreOffice.
"""
import base64, json, os, re, shutil, sys, tempfile, unicodedata

try:
    import pymupdf
except ImportError:
    sys.exit("Missing a library. Run: pip install pymupdf")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_pages import TEXT_TYPES, WORD_TYPES, text_to_pdf, to_pdf  # noqa: E402  (same Word-to-PDF step as the page copies)

COLOURS = {"strength": "#6ed926", "suggestion": "#f97316", "weakness": "#ef4444", "question": "#8b5cf6"}
LABELS = {"strength": "Strength", "suggestion": "Suggestion", "weakness": "Weakness", "question": "Question"}


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    return "".join(ch for ch in w if ch.isalnum())


def rgb(hexcol):
    h = hexcol.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def find(doc, words, quote, page):
    q = [t for t in map(norm, quote.split()) if t]
    if not q:
        return None
    order = [page - 1] + list(range(len(doc)))
    for pi in dict.fromkeys(p for p in order if 0 <= p < len(doc)):
        ws = [w for w in words[pi] if norm(w[4])]
        nw = [norm(w[4]) for w in ws]
        for i in range(len(nw) - len(q) + 1):
            if nw[i:i + len(q)] == q:
                return pi, ws[i:i + len(q)]
    return None


def line_rects(ws):
    rects = []                                   # one box per line the quote runs across
    for x0, y0, x1, y1, *_ in ws:
        r = rects[-1] if rects else None
        if r and abs(r[1] - y0) < 2:
            r[2], r[3] = max(r[2], x1), max(r[3], y1)
        else:
            rects.append([x0, y0, x1, y1])
    return [pymupdf.Rect(r) for r in rects]


def main():
    args = sys.argv[1:]
    embed = None
    if "--embed" in args:
        i = args.index("--embed"); embed = args[i + 1]; del args[i:i + 2]
    if len(args) != 3:
        sys.exit(__doc__)
    src, rep, out = args
    ext = os.path.splitext(src)[1].lower()
    if ext != ".pdf" and ext not in WORD_TYPES | TEXT_TYPES:
        sys.exit(f"{ext} has no pages to annotate.")
    report = json.load(open(rep, encoding="utf-8"))
    num = {}
    for ci, c in enumerate(report["criteria"]):
        for j, a in enumerate(x for x in report["annotations"] if x.get("c") == c["id"]):
            num[a["id"]] = f"{ci + 1}.{j + 1}"
    names = {c["id"]: c.get("name", "") for c in report["criteria"]}

    tmp = tempfile.mkdtemp()
    try:
        doc = pymupdf.open(src if ext == ".pdf" else text_to_pdf(src, tmp) if ext in TEXT_TYPES else to_pdf(src, tmp))
        words = [p.get_text("words") for p in doc]
        placed = missed = 0
        for a in report["annotations"]:
            hit = find(doc, words, a.get("quote", ""), a.get("page", 1))
            if not hit:
                print(f"Quote not found, left out: {a['id']}: {a.get('quote', '')!r}", file=sys.stderr)
                missed += 1
                continue
            pi, ws = hit
            kind = a.get("type", "suggestion")
            page = doc[pi]                       # keep the page alive while its annotation is edited
            annot = page.add_highlight_annot(line_rects(ws))
            annot.set_colors(stroke=rgb(COLOURS.get(kind, "#f0c04a")))
            head = f"{num.get(a['id'], '')} {LABELS.get(kind, kind.title())}"
            if a.get("c"):
                head += f" · Criterion {a['c']}" + (f": {names[a['c']]}" if names.get(a["c"]) else "")
            annot.set_info(title="IB grader", subject=head.strip(), content=f"{head.strip()}\n\n{a['text']}")
            annot.set_opacity(.45)
            annot.update()
            placed += 1
        doc.save(out, garbage=3, deflate=True)
        print(f"{placed} comments added, {missed} left out -> {out}", file=sys.stderr)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if embed:
        html = open(embed, encoding="utf-8").read()
        b64 = base64.b64encode(open(out, "rb").read()).decode()
        name = re.sub(r"[^\w .-]", "", os.path.splitext(os.path.basename(src))[0]) + " - annotated.pdf"
        tag = f'<script type="text/plain" id="pdf-data" data-name="{name}">{b64}</script>'
        html, n = re.subn(r'<script type="text/plain" id="pdf-data"[^>]*>[^<]*</script>', lambda m: tag, html, count=1)
        if not n:
            html = html.replace('<script type="application/json" id="doc-data">', tag + "\n" + '<script type="application/json" id="doc-data">', 1)
            if tag not in html:
                sys.exit("Could not find where to put the PDF in the report (no doc-data block).")
        open(embed, "w", encoding="utf-8").write(html)
        print(f"Embedded in {embed}", file=sys.stderr)


if __name__ == "__main__":
    main()
