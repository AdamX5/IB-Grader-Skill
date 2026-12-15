"""Tests for scripts/aggregate.py and scripts/wordcount.py. Run: python3 -m unittest discover tests"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, ".claude", "skills", "ib-grader")
AGG = os.path.join(SKILL, "scripts", "aggregate.py")
WC = os.path.join(SKILL, "scripts", "wordcount.py")
TOK = os.path.join(SKILL, "criteria", "tok-essay.md")
EE = os.path.join(SKILL, "criteria", "extended-essay.md")


def member(role, marks):
    return {
        "role": role,
        "component": "x",
        "criteria": [
            {"id": cid, "mark": m, "band": "", "confidence": "medium",
             "evidence": ["quote"], "justification": "", "to_reach_next_band": ""}
            for cid, m in marks.items()
        ],
        "flags": [],
        "notes": "",
    }


def run(criteria, members):
    d = tempfile.mkdtemp()
    cdir = os.path.join(d, "council")
    os.mkdir(cdir)
    for i, m in enumerate(members, 1):
        with open(os.path.join(cdir, f"{i:02d}.json"), "w") as f:
            f.write(m if isinstance(m, str) else json.dumps(m))
    out = os.path.join(d, "agg.json")
    p = subprocess.run([sys.executable, AGG, "--criteria", criteria, "--council-dir", cdir, "--out", out],
                       capture_output=True, text=True)
    res = json.load(open(out)) if os.path.exists(out) else None
    return p.returncode, res, p.stderr


class Aggregate(unittest.TestCase):
    def test_tok_median_and_contested(self):
        marks = [6, 6, 7, 7, 7, 8, 5, 6]
        code, r, _ = run(TOK, [member(f"m{i}", {"TOK": m}) for i, m in enumerate(marks)])
        self.assertEqual(code, 0)
        c = r["criteria"][0]
        self.assertEqual(c["median"], 6.5)
        self.assertEqual(r["total_rounded"], 7)  # round half up, not banker's (which gives 6)
        self.assertTrue(c["contested"])          # 5..8 spans 3 marks and 2+ bands
        self.assertIsNone(r["grade"])            # no boundaries in draft file

    def test_one_mark_split_not_contested(self):
        code, r, _ = run(TOK, [member("a", {"TOK": 6}), member("b", {"TOK": 7})])
        self.assertEqual(code, 0)
        self.assertFalse(r["criteria"][0]["contested"])

    def test_ee_cross_band_contested(self):
        def ee(d):
            return {"A": 4, "B": 4, "C": 4, "D": d, "E": 2}  # spec order matters
        code, r, _ = run(EE, [member("a", ee(5)), member("b", ee(7))])
        self.assertEqual(code, 0)
        d = next(c for c in r["criteria"] if c["id"] == "D")
        self.assertTrue(d["contested"])
        self.assertEqual(r["total_max"], 30)

    def test_out_of_range_rejected_but_rest_aggregated(self):
        code, r, err = run(TOK, [member("a", {"TOK": 11}), member("b", {"TOK": 6}), "not json"])
        self.assertEqual(code, 2)
        self.assertIn("mark 11", err)
        self.assertEqual(r["criteria"][0]["n"], 1)
        self.assertEqual(len(r["members_rejected"]), 2)

    def test_wrong_criterion_ids_rejected(self):
        code, r, err = run(EE, [member("a", {"A": 1, "B": 1, "C": 1, "E": 1})])
        self.assertEqual(code, 2)
        self.assertIn("criterion ids", err)


class WordCount(unittest.TestCase):
    def test_bibliography_split(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "e.txt")
        with open(p, "w") as f:
            f.write("One two three — four.\n\nBibliography\nSmith, J. (2020). Book.\n")
        out = subprocess.run([sys.executable, WC, p], capture_output=True, text=True).stdout
        self.assertIn("total_words_approx: 9", out)
        self.assertIn("words_before_bibliography_approx: 4", out)


LETTER_SPEC = """```json criteria-spec
{"component": "letter-test", "mode": "analytic", "total_max": 10,
 "criteria": [{"id": "A", "name": "a", "max": 5, "bands": [{"label": "0-2", "min": 0, "max": 2}, {"label": "3-5", "min": 3, "max": 5}]},
              {"id": "B", "name": "b", "max": 5, "bands": [{"label": "0-2", "min": 0, "max": 2}, {"label": "3-5", "min": 3, "max": 5}]}],
 "grade_scale": ["E", "D", "C", "B", "A"],
 "grade_boundaries": [{"grade": "E", "min": 0}, {"grade": "D", "min": 3}, {"grade": "C", "min": 5}, {"grade": "B", "min": 7}, {"grade": "A", "min": 9}],
 "boundaries_indicative": true}
```"""


class LetterGrades(unittest.TestCase):
    def spec(self, text=LETTER_SPEC):
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
        f.write(text); f.close()
        return f.name

    def test_letter_grade_from_boundaries(self):
        seven = [member(f"m{i}", {"A": a, "B": b}) for i, (a, b) in enumerate([(4, 3), (4, 4), (3, 3), (4, 3), (5, 4), (4, 3), (3, 4)])]
        code, r, _ = run(self.spec(), seven)
        self.assertEqual(code, 0)
        self.assertEqual(r["total_rounded"], 7)          # medians 4 + 3, whole marks with 7 voters
        self.assertEqual(r["grade"], "B")
        self.assertEqual(r["grade_scale"], ["E", "D", "C", "B", "A"])

    def test_boundary_grade_must_be_on_scale(self):
        code, _, err = run(self.spec(LETTER_SPEC.replace('"grade": "A"', '"grade": "F"')), [member("a", {"A": 1, "B": 1})])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
