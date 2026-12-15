#!/usr/bin/env python3
"""Build the HTML grade report.

    python3 build_report.py <report.json> <essay file> <out.html> [--no-pdf]

report.json is the overseer's data (format: templates/report-data.md). The essay file is the
student's own file (.pdf, .docx and other Word types, .txt or .md); it is drawn as exact page
copies (scripts/render_pages.py) and, unless --no-pdf, a copy with every annotation as a PDF
comment is embedded for "Download PDF with annotations" (scripts/annotate_pdf.py).

The data is checked first; nothing is written if it is inconsistent. The result is one
self-contained HTML file with no outside requests.
"""
import json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "templates", "report.html")


def check(R):
    errs = []
    need = ["title", "session", "criteriaFor", "grade", "total", "max", "criteria", "general", "annotations", "plan", "examiners"]
    errs += [f"missing field: {k}" for k in need if k not in R]
    if errs:
        return errs
    ids = [c.get("id") for c in R["criteria"]]
    if len(set(ids)) != len(ids):
        errs.append("criterion ids repeat")
    for c in R["criteria"]:
        for k in ("id", "name", "mark", "max", "band", "level", "strand", "fb", "yes", "no"):
            if k not in c:
                errs.append(f"criterion {c.get('id')}: missing {k}")
        if isinstance(c.get("mark"), int) and isinstance(c.get("max"), int) and not 0 <= c["mark"] <= c["max"]:
            errs.append(f"criterion {c['id']}: mark {c['mark']} outside 0..{c['max']}")
        rb = (R.get("rubric") or {}).get("criteria", {}).get(c.get("id"))
        if rb and len(rb.get("desc", [])) != c.get("max", -1) + 1:
            errs.append(f"rubric {c['id']}: needs {c.get('max', 0) + 1} descriptors (0..max), has {len(rb.get('desc', []))}")
    if sum(c.get("mark", 0) for c in R["criteria"]) != R["total"]:
        errs.append(f"total {R['total']} is not the sum of the criterion marks")
    if sum(c.get("max", 0) for c in R["criteria"]) != R["max"]:
        errs.append(f"max {R['max']} is not the sum of the criterion maxima")
    scale = R.get("gradeScale")
    if R["grade"] not in (None, "") and scale and str(R["grade"]) not in scale:
        errs.append(f"grade {R['grade']!r} is not on gradeScale {scale}")
    aids = [a.get("id") for a in R["annotations"]]
    if len(set(aids)) != len(aids):
        errs.append("annotation ids repeat")
    for a in R["annotations"]:
        if a.get("c") not in ids:
            errs.append(f"annotation {a.get('id')}: unknown criterion {a.get('c')!r}")
        if a.get("type") not in ("strength", "suggestion", "weakness", "question"):
            errs.append(f"annotation {a.get('id')}: type {a.get('type')!r}")
        if not (a.get("quote") or "").strip():
            errs.append(f"annotation {a.get('id')}: empty quote")
    sids = []
    for sec in R["plan"]:
        if sec.get("c") is not None and sec["c"] not in ids:
            errs.append(f"plan section: unknown criterion {sec['c']!r}")
        for st in sec.get("steps", []):
            sids.append(st.get("id"))
            for f in st.get("fixes", []):
                if f not in aids:
                    errs.append(f"step {st.get('id')}: fixes unknown annotation {f!r}")
            if not st.get("how"):
                errs.append(f"step {st.get('id')}: no actions")
    if len(set(sids)) != len(sids):
        errs.append("step ids repeat")
    for e in R["examiners"]:
        if set(e.get("marks", {})) != set(ids):
            errs.append(f"examiner {e.get('name')}: marks must cover exactly {ids}")
    return errs


def js(obj):
    # safe inside <script>: no "</script>", no HTML comment openers, no line separators
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--") \
        .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def main():
    a = sys.argv[1:]
    no_pdf = "--no-pdf" in a
    a = [x for x in a if x != "--no-pdf"]
    if len(a) != 3:
        sys.exit(__doc__)
    data_path, essay, out = a
    R = json.load(open(data_path, encoding="utf-8"))
    errs = check(R)
    if errs:
        sys.exit("report.json is not consistent:\n- " + "\n- ".join(errs))
    tmp = tempfile.mkdtemp()
    doc_json = os.path.join(tmp, "doc.json")
    r = subprocess.run([sys.executable, os.path.join(HERE, "render_pages.py"), essay, doc_json], capture_output=True, text=True)
    sys.stderr.write(r.stderr)
    if r.returncode:
        sys.exit("Could not make the page copies (see above).")
    doc = json.load(open(doc_json, encoding="utf-8"))
    html = open(TEMPLATE, encoding="utf-8").read()
    html = html.replace("/*@REPORT_DATA@*/null", js(R), 1)
    html = html.replace("/*@DOC_DATA@*/", js(doc), 1)
    html = re.sub(r"<title>.*?</title>", "<title>" + re.sub(r"[<&]", "", R["title"]) + " · grade report</title>", html, count=1)
    open(out, "w", encoding="utf-8").write(html)
    if not no_pdf:
        ann = os.path.join(tmp, "ann.json")
        json.dump({"criteria": [{"id": c["id"], "name": c["name"]} for c in R["criteria"]], "annotations": R["annotations"]},
                  open(ann, "w", encoding="utf-8"))
        r = subprocess.run([sys.executable, os.path.join(HERE, "annotate_pdf.py"), essay, ann, os.path.join(tmp, "annotated.pdf"), "--embed", out],
                           capture_output=True, text=True)
        sys.stderr.write(r.stderr)
        if r.returncode:
            print("note: the annotated PDF could not be made; the report's download button will ask Claude instead.", file=sys.stderr)
    print(f"{os.path.getsize(out) // 1024} KB -> {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
