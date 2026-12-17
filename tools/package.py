#!/usr/bin/env python3
"""Zip each skill into downloads/<skill>.zip so people can upload it to the Claude app.

Run after any change to a skill:  python3 tools/package.py
Check without writing:            python3 tools/package.py --check
Zips are reproducible: same files in, same bytes out.
"""
import io, pathlib, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "downloads"
SKIP = {"__pycache__", ".DS_Store"}


def build(folder):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(folder.rglob("*")):
            if f.is_file() and not SKIP & set(f.parts):
                info = zipfile.ZipInfo(f"{folder.name}/{f.relative_to(folder).as_posix()}", (2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, f.read_bytes())
    return buf.getvalue()


def contents(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {n: z.read(n) for n in z.namelist()}


def main():
    check = "--check" in sys.argv
    OUT.mkdir(exist_ok=True)
    skills = sorted(p.parent for p in ROOT.glob("*/skills/*/SKILL.md"))
    stale = []
    for s in skills:
        data, path = build(s), OUT / f"{s.name}.zip"
        if check:
            if not path.exists() or contents(path.read_bytes()) != contents(data):
                stale.append(s.name)
        else:
            path.write_bytes(data)
    extra = {p.stem for p in OUT.glob("*.zip")} - {s.name for s in skills}
    if check and (stale or extra):
        sys.exit(f"Out of date: {sorted(stale)}  No matching skill: {sorted(extra)}. Run: python3 tools/package.py")
    print(f"{len(skills)} skills {'match their zips' if check else 'packaged into downloads/'}")


if __name__ == "__main__":
    main()
