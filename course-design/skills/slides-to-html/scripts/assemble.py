#!/usr/bin/env python3
"""Assemble a self-contained lesson page (engine 2.0): fonts, core, direction, deck CSS/JS all inlined.

  python3 scripts/assemble.py deck.body.html --direction signal-map --title "Who really sent this email?" \
      [--css deck.css] [--js deck.js] [--tokens brand.css] [--lang en] [--theme dark|light] \
      [--build student|instructor|both] --out build/email-auth

Writes <out>.html (student build) and/or <out>-instructor.html. The student build has every aside.notes,
[data-instructor-only] element, notes button and notes drawer removed at generation time (CSS hiding is not security).
Fails if the body loads anything from the network.
"""
import argparse, base64, pathlib, re, sys

SKILL = pathlib.Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
DIRECTIONS = sorted(p.name for p in (ASSETS / "directions").iterdir() if p.is_dir())
FONTS = [("Fraunces", "fraunces-latin-400-normal.woff2", 400, "normal"),
         ("Fraunces", "fraunces-latin-600-normal.woff2", 600, "normal"),
         ("Fraunces", "fraunces-latin-600-italic.woff2", 600, "italic"),
         ("IBM Plex Sans", "ibm-plex-sans-latin-400-normal.woff2", 400, "normal"),
         ("IBM Plex Sans", "ibm-plex-sans-latin-500-normal.woff2", 500, "normal"),
         ("IBM Plex Sans", "ibm-plex-sans-latin-600-normal.woff2", 600, "normal"),
         ("JetBrains Mono", "jetbrains-mono-latin-400-normal.woff2", 400, "normal"),
         ("JetBrains Mono", "jetbrains-mono-latin-600-normal.woff2", 600, "normal")]
CSP = "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; font-src data:; img-src data: blob:; media-src data: blob:"

NETWORK = [r'<script[^>]+\bsrc\s*=', r'<link[^>]+\bhref\s*=\s*["\']?https?:', r'<(?:img|video|audio|source|iframe|embed|object)[^>]+\bsrc\s*=\s*["\']?(?:https?:)?//',
           r'url\(\s*["\']?(?:https?:)?//', r'@import', r'\bfetch\s*\(', r'XMLHttpRequest', r'WebSocket\s*\(', r'navigator\.sendBeacon']

def font_css():
    out = []
    for fam, f, w, style in FONTS:
        p = ASSETS / "fonts" / f
        b64 = base64.b64encode(p.read_bytes()).decode()
        out.append(f'@font-face{{font-family:"{fam}";font-style:{style};font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{b64}) format("woff2")}}')
    return "\n".join(out)

def check_network(label, text):
    bad = [pat for pat in NETWORK if re.search(pat, text, re.I)]
    if bad:
        sys.exit(f"ERROR: {label} would make a network request or load remote code ({', '.join(bad)}). Inline it or remove it.")

def strip_instructor(body):
    body = re.sub(r'<aside\b[^>]*class="[^"]*\bnotes\b[^"]*"[^>]*>.*?</aside>\s*', '', body, flags=re.S)
    body = re.sub(r'<(\w+)\b[^>]*\bdata-instructor-only\b[^>]*>.*?</\1>\s*', '', body, flags=re.S)
    body = re.sub(r'<button\b[^>]*data-action="notes"[^>]*>.*?</button>\s*', '', body, flags=re.S)
    body = re.sub(r'<aside\b[^>]*class="[^"]*\bnotes-drawer\b[^"]*"[^>]*>.*?</aside>\s*', '', body, flags=re.S)
    return body

def page(body, a, build):
    d = ASSETS / "directions" / a.direction
    css = [font_css(), (ASSETS / "engine" / "core.css").read_text()]
    if a.tokens: css.append(pathlib.Path(a.tokens).read_text())
    css.append((d / "direction.css").read_text())
    css += [pathlib.Path(c).read_text() for c in a.css]
    js = [(ASSETS / "engine" / "core.js").read_text(), (d / "direction.js").read_text()] + [pathlib.Path(j).read_text() for j in a.js]
    for j in js:
        if "</script" in j.lower(): sys.exit("ERROR: a script contains </script")
    title = a.title + (" · instructor" if build == "instructor" else "")
    scripts = "\n".join(f"<script>\n{j}\n</script>" for j in js)
    return f'''<!DOCTYPE html>
<html lang="{a.lang}" data-theme="{a.theme}" data-direction="{a.direction}" data-build="{build}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="generator" content="slides-to-html engine 2.0">
<title>{title}</title>
<style>
{chr(10).join(css)}
</style>
</head>
<body>
{body}
{scripts}
</body>
</html>
'''

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("body"); ap.add_argument("--direction", default="signal-map", choices=DIRECTIONS)
    ap.add_argument("--title", required=True); ap.add_argument("--lang", default="en")
    ap.add_argument("--theme", default="dark", choices=["dark", "light"])
    ap.add_argument("--css", action="append", default=[]); ap.add_argument("--js", action="append", default=[])
    ap.add_argument("--tokens", help="CSS file overriding the :root and [data-theme=light] tokens for another brand")
    ap.add_argument("--build", default="both", choices=["student", "instructor", "both"])
    ap.add_argument("--out", required=True, help="output path without extension")
    a = ap.parse_args()
    body = pathlib.Path(a.body).read_text()
    check_network("body", body)
    for f in a.css + a.js + ([a.tokens] if a.tokens else []): check_network(f, pathlib.Path(f).read_text())
    out = pathlib.Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    builds = ["student", "instructor"] if a.build == "both" else [a.build]
    for b in builds:
        html = page(strip_instructor(body) if b == "student" else body, a, b)
        path = out.with_name(out.name + ("-instructor" if b == "instructor" else "") + ".html")
        path.write_text(html)
        print(f"{path}  {len(html)//1024} KB  ({b} build, direction {a.direction})")
        if b == "student" and re.search(r'class="[^"]*\bnotes(?:-drawer)?\b|data-instructor-only|data-action="notes"', html):
            sys.exit("ERROR: instructor-only content survived in the student build")

if __name__ == "__main__":
    main()
