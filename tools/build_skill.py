#!/usr/bin/env python3
"""Zip .claude/skills/ib-grader/ into dist/ib-grader.skill.

The archive is byte-for-byte reproducible (sorted entries, fixed timestamps,
fixed permissions), so rebuilding an unchanged skill produces an unchanged
file and CI commits only when the skill really changed.
Leaves out criteria/local/* (the user's own IB text) apart from its README,
and caches.
"""
import pathlib, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / ".claude" / "skills" / "ib-grader"
OUT = ROOT / "dist" / "ib-grader.skill"
EPOCH = (1980, 1, 1, 0, 0, 0)


def keep(rel: pathlib.PurePosixPath) -> bool:
    parts = rel.parts
    if "__pycache__" in parts or rel.name in (".DS_Store",) or rel.suffix == ".pyc":
        return False
    if parts[:2] == ("criteria", "local") and rel.name != "README.md":
        return False
    return True


def main() -> int:
    files = sorted(
        p for p in SRC.rglob("*")
        if p.is_file() and keep(pathlib.PurePosixPath(p.relative_to(SRC).as_posix()))
    )
    OUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in files:
            info = zipfile.ZipInfo("ib-grader/" + p.relative_to(SRC).as_posix(), EPOCH)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if p.suffix == ".py" else 0o644) << 16
            info.create_system = 3
            z.writestr(info, p.read_bytes())
    print(f"{OUT.relative_to(ROOT)}: {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
