#!/usr/bin/env python3
"""Approximate word count for an essay text file.

Counts whitespace-separated tokens containing at least one letter or digit.
This is an approximation: the IB excludes some material (e.g. bibliography,
citation footnotes, headings, tables) depending on the component, and this
script cannot know which parts those are. If a line reading exactly
'Bibliography', 'References' or 'Works Cited' (case-insensitive) is found,
a second count stopping at that line is also reported.
"""
import re
import sys

STOP = re.compile(r"^\s*(bibliography|references|works cited|sources)\s*:?\s*$", re.I)
WORD = re.compile(r"[A-Za-z0-9À-ɏ]")


def count(lines):
    return sum(1 for ln in lines for tok in ln.split() if WORD.search(tok))


def main(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    total = count(lines)
    body = None
    for i, ln in enumerate(lines):
        if STOP.match(ln):
            body = count(lines[:i])
            break
    print(f"total_words_approx: {total}")
    if body is not None:
        print(f"words_before_bibliography_approx: {body}")
    else:
        print("words_before_bibliography_approx: n/a (no bibliography heading found)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: wordcount.py <essay.txt>")
    main(sys.argv[1])
