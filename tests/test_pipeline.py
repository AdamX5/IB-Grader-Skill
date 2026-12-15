"""Tests for the guide gate, quote check, descriptor-check rulings and report data checks.
Run: python3 -m unittest discover tests  (needs PyMuPDF for the guide tests)."""
import json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, ".claude", "skills", "ib-grader", "scripts")
sys.path.insert(0, S)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_aggregate import LETTER_SPEC, member, run  # noqa: E402


def py(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True)


class QuoteCheck(unittest.TestCase):
    def test_finds_invented_quotes_and_skips_absences(self):
        d = tempfile.mkdtemp(); c = os.path.join(d, "council"); os.mkdir(c)
        essay = os.path.join(d, "essay.txt")
        open(essay, "w").write("Victor’s narration works less as a confession\nthan as a defence. The end.")
        ok = member("ok", {"A": 3}); ok["criteria"][0]["evidence"] = ["narration works less as a confession than as a defence", "ABSENT: no counter-argument"]
        bad = member("bad", {"A": 3}); bad["criteria"][0]["evidence"] = ["Victor confesses everything"]
        ell = member("ell", {"A": 3}); ell["criteria"][0]["evidence"] = ["Victor's narration ... a defence"]
        for n, m in (("ok", ok), ("bad", bad), ("ell", ell)):
            json.dump(m, open(os.path.join(c, n + ".json"), "w"))
        r = py(os.path.join(S, "verify_quotes.py"), essay, c)
        self.assertEqual(r.returncode, 3)
        self.assertEqual(list(json.loads(r.stdout)["members"]), ["bad.json"])


class DescriptorCheck(unittest.TestCase):
    def test_rulings_move_one_mark_within_range(self):
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False); f.write(LETTER_SPEC); f.close()
        d = tempfile.mkdtemp(); cdir = os.path.join(d, "council"); os.mkdir(cdir)
        for i, (a, b) in enumerate([(5, 3)] * 7):
            json.dump(member(f"m{i}", {"A": a, "B": b}), open(os.path.join(cdir, f"{i}.json"), "w"))
        chk = os.path.join(d, "check.json")
        json.dump({"criteria": [{"id": "A", "ruling": "up"}, {"id": "B", "ruling": "down"}]}, open(chk, "w"))
        out = os.path.join(d, "agg.json")
        r = py(os.path.join(S, "aggregate.py"), "--criteria", f.name, "--council-dir", cdir, "--out", out, "--check", chk)
        self.assertEqual(r.returncode, 0, r.stderr)
        g = json.load(open(out))
        self.assertEqual([c["final"] for c in g["criteria"]], [5, 2])   # A capped at max, B down one
        self.assertEqual(g["total_final"], 7)
        self.assertEqual(g["grade_final"], "B")


class GuideGate(unittest.TestCase):
    def test_session_fit(self):
        from guide import session_fit
        self.assertTrue(session_fit(2026, "May 2028")[0])
        self.assertFalse(session_fit(2026, "May 2025")[0])          # guide too new
        self.assertFalse(session_fit(2019, "November 2027")[0])     # likely replaced
        self.assertFalse(session_fit(2026, "")[0])                  # no session

    def test_verify_against_a_guide(self):
        try:
            import pymupdf
        except ImportError:
            self.skipTest("PyMuPDF not installed")
        d = tempfile.mkdtemp(); pdf = os.path.join(d, "g.pdf")
        doc = pymupdf.open(); p = doc.new_page()
        p.insert_text((72, 72), "Criterion A: Knowledge")
        p.insert_text((72, 100), "The essay shows little knowledge.")
        doc.set_metadata({"author": "International Baccalaureate", "subject": "First assessment 2026"}); doc.save(pdf)
        md = os.path.join(d, "c.md")
        open(md, "w").write("## Criterion A: Knowledge (0-1)\n\n| Marks | Descriptor |\n|---|---|\n| 1 | The essay shows little knowledge. |\n")
        self.assertEqual(py(os.path.join(S, "guide.py"), "verify", md, pdf).returncode, 0)
        open(md, "w").write("## Criterion A: Knowledge (0-1)\n\n| Marks | Descriptor |\n|---|---|\n| 1 | The essay shows some knowledge. |\n")
        self.assertEqual(py(os.path.join(S, "guide.py"), "verify", md, pdf).returncode, 3)
        info = json.loads(py(os.path.join(S, "guide.py"), "inspect", pdf).stdout)
        self.assertTrue(info["official_ib"]); self.assertEqual(info["first_assessment"], 2026)


class ReportData(unittest.TestCase):
    def test_inconsistent_data_is_refused(self):
        from build_report import check
        R = {"title": "t", "session": "May 2028", "criteriaFor": "May 2028", "grade": "B", "gradeScale": ["E", "D", "C", "B", "A"],
             "total": 3, "max": 5, "general": [], "plan": [{"c": "A", "why": "", "steps": [{"id": "s1", "fixes": ["zz"], "how": []}]}],
             "examiners": [{"name": "x", "marks": {}}],
             "criteria": [{"id": "A", "name": "a", "mark": 4, "max": 5, "band": [3, 5], "level": "4 of 5", "strand": {}, "fb": [], "yes": [], "no": []}],
             "annotations": [{"id": "a1", "c": "Q", "type": "praise", "quote": ""}]}
        errs = " ".join(check(R))
        for bit in ("total 3", "unknown criterion 'Q'", "type 'praise'", "empty quote", "unknown annotation 'zz'", "no actions", "examiner x"):
            self.assertIn(bit, errs)


if __name__ == "__main__":
    unittest.main()
