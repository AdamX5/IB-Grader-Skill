#!/usr/bin/env python3
"""Derive the skill's report template from the design sample.

    python3 tools/make_template.py

design/examples/report-v3.html is where the report is designed and tested, with sample data.
This copies it to .claude/skills/ib-grader/templates/report.html with the sample removed: the
data object, the page copies and the embedded PDF become slots that scripts/build_report.py
fills, and the sample-only shortcuts go. Run it after every change to the design.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(ROOT, "design", "examples", "report-v3.html")
dst = os.path.join(ROOT, ".claude", "skills", "ib-grader", "templates", "report.html")
s = open(src, encoding="utf-8").read()


def cut(pattern, repl, flags=re.S):
    global s
    s, n = re.subn(pattern, repl, s, count=1, flags=flags)
    if n != 1:
        sys.exit(f"template: pattern not found: {pattern[:60]}")


cut(r"/\* ================= data the overseer fills in =================.*?\nconst R = \{.*?\n\};\n",
    "/* the report data, written by the overseer as report.json; see templates/report-data.md */\nconst R = /*@REPORT_DATA@*/null;\n")
cut(r'<script type="text/plain" id="pdf-data"[^>]*>[^<]*</script>\n?', "")
cut(r'<script type="application/json" id="doc-data">.*?</script>', '<script type="application/json" id="doc-data">/*@DOC_DATA@*/</script>')
cut(r'<p class="note">Sample data:[^<]*</p>', '<p class="note">A prediction by an AI marking council, not an IB mark.</p>')
cut(r' \|\| location\.hash === "#celebrate"', "")
cut(r"<title>.*?</title>", "<title>IB grade report</title>")
os.makedirs(os.path.dirname(dst), exist_ok=True)
open(dst, "w", encoding="utf-8").write(s)
print(f"{len(s) // 1024} KB -> {dst}")
