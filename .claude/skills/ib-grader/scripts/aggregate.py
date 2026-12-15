#!/usr/bin/env python3
"""Aggregate council marks deterministically.

Reads the machine-readable spec (the ```json criteria-spec block) from a
criteria file, validates every council JSON file in a directory against it,
and writes per-criterion statistics plus a total and (if boundaries exist)
a grade. With --check, the descriptor check's rulings move each criterion's
rounded median by at most one mark ("final", "total_final", "grade_final").

Grades can be numbers (Diploma subjects: 1-7) or letters (TOK, the Extended
Essay and Career-related Programme core components: A-E). The spec's
optional "grade_scale" lists them lowest first; boundary grades must be on it.

Contested rule: a criterion is contested when council marks span >= 2 marks
AND fall in more than one markband. A 1-mark disagreement inside or across
a band edge is normal examiner variation and is not flagged.

Exit codes: 0 ok, 1 usage/spec error, 2 validation errors in council files
(details printed; valid files are still aggregated into the output).
"""
import argparse
import glob
import json
import math
import os
import re
import statistics
import sys

SPEC_RE = re.compile(r"```json\s+criteria-spec\s*\n(.*?)\n```", re.S)


def load_spec(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = SPEC_RE.search(text)
    if not m:
        sys.exit(f"spec error: no ```json criteria-spec block in {path}")
    spec = json.loads(m.group(1))
    for c in spec["criteria"]:
        bands = c["bands"]
        covered = sorted(v for b in bands for v in range(b["min"], b["max"] + 1))
        if covered != list(range(0, c["max"] + 1)):
            sys.exit(f"spec error: bands for criterion {c['id']} do not cover 0..{c['max']} exactly once")
    scale = spec.get("grade_scale")
    if scale is not None and (not isinstance(scale, list) or not scale or len(set(scale)) != len(scale)):
        sys.exit("spec error: grade_scale must be a non-empty list of distinct grades, lowest first")
    for g in spec.get("grade_boundaries") or []:
        if scale and g["grade"] not in scale:
            sys.exit(f"spec error: boundary grade {g['grade']!r} is not in grade_scale {scale}")
    total = sum(c["max"] for c in spec["criteria"])
    if total != spec["total_max"]:
        sys.exit(f"spec error: criteria maxima sum to {total}, total_max is {spec['total_max']}")
    return spec


def band_of(criterion, mark):
    for i, b in enumerate(criterion["bands"]):
        if b["min"] <= mark <= b["max"]:
            return i, b["label"]
    raise ValueError(mark)


def percentile(sorted_vals, q):
    """Linear-interpolation percentile (same as numpy's default)."""
    if len(sorted_vals) == 1:
        return float(sorted_vals[0])
    pos = (len(sorted_vals) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def validate(doc, spec, fname):
    errs = []
    ids = [c["id"] for c in spec["criteria"]]
    got = doc.get("criteria")
    if not isinstance(got, list):
        return [f"{fname}: 'criteria' missing or not a list"]
    got_ids = [c.get("id") for c in got]
    if got_ids != ids:
        errs.append(f"{fname}: criterion ids {got_ids} != expected {ids}")
    for c in got:
        spec_c = next((s for s in spec["criteria"] if s["id"] == c.get("id")), None)
        if spec_c is None:
            continue
        mk = c.get("mark")
        if not isinstance(mk, int) or isinstance(mk, bool) or not 0 <= mk <= spec_c["max"]:
            errs.append(f"{fname}: criterion {c.get('id')} mark {mk!r} not an integer in 0..{spec_c['max']}")
        if not c.get("evidence"):
            errs.append(f"{fname}: criterion {c.get('id')} has no evidence")
    return errs


def grade_for(total, spec):
    gb = spec.get("grade_boundaries")
    if not gb:
        return None
    for g in sorted(gb, key=lambda g: g["min"], reverse=True):
        if total >= g["min"]:
            return g["grade"]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--criteria", required=True)
    ap.add_argument("--council-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", help="descriptor-check JSON: applies its keep/down/up rulings (one mark at most) to give the final marks")
    a = ap.parse_args()

    spec = load_spec(a.criteria)
    files = sorted(glob.glob(os.path.join(a.council_dir, "*.json")))
    if not files:
        sys.exit("usage error: no council JSON files found")

    docs, errors = [], []
    for fp in files:
        name = os.path.basename(fp)
        try:
            with open(fp, encoding="utf-8") as f:
                doc = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            errors.append(f"{name}: unreadable JSON ({e})")
            continue
        errs = validate(doc, spec, name)
        if errs:
            errors.extend(errs)
        else:
            docs.append((name, doc))

    per = []
    for c in spec["criteria"]:
        marks = sorted(
            next(x["mark"] for x in d["criteria"] if x["id"] == c["id"]) for _, d in docs
        )
        if not marks:
            continue
        bands = {band_of(c, m)[0] for m in marks}
        spread = marks[-1] - marks[0]
        med = statistics.median(marks)
        per.append({
            "id": c["id"],
            "name": c.get("name", ""),
            "max": c["max"],
            "marks": marks,
            "n": len(marks),
            "median": med,
            "p25": percentile(marks, 0.25),
            "p75": percentile(marks, 0.75),
            "min": marks[0],
            "max_awarded": marks[-1],
            "spread": spread,
            "median_band": band_of(c, math.floor(med + 0.5))[1],
            "contested": spread >= 2 and len(bands) > 1,
        })

    rulings = {}
    if a.check:
        with open(a.check, encoding="utf-8") as f:
            rulings = {c["id"]: c.get("ruling", "keep") for c in json.load(f).get("criteria", [])}
    step = {"keep": 0, "down": -1, "up": 1}
    for p in per:
        base = math.floor(p["median"] + 0.5)
        r = rulings.get(p["id"], "keep")
        if r not in step:
            sys.exit(f"check error: ruling {r!r} for criterion {p['id']} is not keep, down or up")
        p["check_ruling"] = r if a.check else None
        p["final"] = min(p["max"], max(0, base + step[r]))

    total_median = sum(p["median"] for p in per)
    total_rounded = math.floor(total_median + 0.5)  # round half up, not banker's rounding
    out = {
        "component": spec["component"],
        "members_used": [n for n, _ in docs],
        "members_rejected": sorted({e.split(":")[0] for e in errors}),
        "validation_errors": errors,
        "criteria": per,
        "total_max": spec["total_max"],
        "total_median_sum": total_median,
        "total_rounded": total_rounded,
        "total_range_p25_p75": [sum(p["p25"] for p in per), sum(p["p75"] for p in per)],
        "grade": grade_for(total_rounded, spec),
        "grade_scale": spec.get("grade_scale"),   # lowest first, e.g. ["1".."7"] or ["E","D","C","B","A"]
        "grade_boundaries_indicative": spec.get("boundaries_indicative", True),
        "contested_criteria": [p["id"] for p in per if p["contested"]],
        "total_final": sum(p["final"] for p in per),
        "grade_final": grade_for(sum(p["final"] for p in per), spec),
        "descriptor_check_applied": bool(a.check),
    }
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps({k: out[k] for k in ("total_rounded", "total_final", "total_max", "grade_final", "contested_criteria", "members_rejected")}))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
