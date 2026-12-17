#!/usr/bin/env python3
"""Checks every skill before a change ships. Standard library only.

  python3 tools/check.py

1. SKILL.md has a name that matches its folder and a description under 1,024 characters.
2. Files that a skill mentions (references/, scripts/, assets/, examples/) exist.
3. Nothing personal slipped in: emails, home-folder paths, school Canvas addresses, long IDs, tokens.
   Add your own private words, one per line, to tools/private-words.txt (git ignores that file).
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEXT = {".md", ".py", ".js", ".json", ".html", ".css", ".tex", ".txt", ".yml", ".svg"}
SAFE_MAIL = re.compile(r"@([\w.-]+\.example|example\.(com|org|edu))\b", re.I)
PRIVATE = [
    ("email address", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")),
    ("home-folder path", re.compile(r"/(Users|home)/(?!you\b|name\b|your)[a-z][\w.-]+/", re.I)),
    ("school Canvas address", re.compile(r"\b(?!canvas|community|www|your|school)[a-z0-9-]+\.instructure\.com", re.I)),
    ("Notion page link", re.compile(r"notion\.(so|com)/\S*[0-9a-f]{32}", re.I)),
    ("Canvas course or assignment ID", re.compile(r"(courses|assignments|canvas_id\W+|course_id\W+)/?\s*[1-9]\d{6,}")),
    ("access token", re.compile(r"\b(ghp_|github_pat_|sk-|xox[bp]-)[\w-]{16,}")),
]
USER_MADE = set()
REF = re.compile(r"(?<![\w/.])((?:references|scripts|assets|examples)/[\w./-]+\.\w+)")


def main():
    errors = []
    extra = ROOT / "tools" / "private-words.txt"
    words = [w.strip() for w in extra.read_text().splitlines() if w.strip()] if extra.exists() else []
    skills = sorted(p.parent for p in ROOT.glob("*/skills/*/SKILL.md"))
    for s in skills:
        t = (s / "SKILL.md").read_text(encoding="utf-8")
        fm = re.match(r"---\n(.*?)\n---\n", t, re.S)
        if not fm:
            errors.append(f"{s.name}: no frontmatter"); continue
        name = re.search(r'^name:\s*"?([\w-]+)"?\s*$', fm[1], re.M)
        d = re.search(r"^description:\s*(>-?\n(?:[ \t]+.*\n?)+|.*)", fm[1], re.M)
        desc = re.sub(r"\s+", " ", re.sub(r"^>-?", "", d[1])).strip().strip('"') if d else ""
        if not name or name[1] != s.name:
            errors.append(f"{s.name}: name doesn't match the folder")
        if not desc or len(desc) > 1024 or "<" in desc:
            errors.append(f"{s.name}: description is empty, over 1,024 characters ({len(desc)}), or has angle brackets")
        for md in s.rglob("*.md"):
            for ref in set(REF.findall(md.read_text(encoding="utf-8"))):
                # a skill may point to a companion skill's file, or to one the user makes
                known = any((o / ref).exists() for o in skills) or ref in USER_MADE
                if not known and not (md.parent / ref).exists():
                    errors.append(f"{s.name}: {md.relative_to(s)} mentions {ref}, which doesn't exist")
    for f in ROOT.rglob("*"):
        rel = f.relative_to(ROOT).as_posix()
        if not f.is_file() or f.suffix not in TEXT or rel.startswith((".git/", "downloads/")) or rel == "tools/private-words.txt":
            continue
        body = re.sub(r"data:[\w/+-]+;base64,[\w+/=]+", "", f.read_text(encoding="utf-8", errors="ignore"))
        for i, line in enumerate(body.splitlines(), 1):
            for label, rx in PRIVATE:
                for m in rx.finditer(line):
                    if label == "email address" and SAFE_MAIL.search(m[0]):
                        continue
                    errors.append(f"{rel}:{i}: possible {label}: {m[0][:60]}")
            errors += [f"{rel}:{i}: private word" for w in words if re.search(rf"\b{re.escape(w)}\b", line, re.I)]
    print("\n".join(errors) or f"{len(skills)} skills checked, no problems found")
    sys.exit(bool(errors))


if __name__ == "__main__":
    main()
