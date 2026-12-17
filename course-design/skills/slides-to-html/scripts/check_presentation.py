#!/usr/bin/env python3
"""Browser QA for engine-2.0 lesson pages (scroll page + present mode).

  python3 scripts/check_presentation.py lesson.html --out qa/ [--student | --instructor] [--axe path/to/axe.min.js] [--chrome /path/to/chrome]

Checks: console errors, network requests, every scene reveals in scroll mode, present-mode stepping forward to the
end and back, keyboard guard on form controls, Esc, built-in components (check, scenario, flip, toggle, peek),
type size at projector resolution, reflow at tablet and phone widths, reduced motion, theme toggle, axe-core WCAG A/AA
in both themes, student-build leak check or instructor notes drawer. Writes qa/report.json, qa/report.md, qa/screens/*.png.
Exit code 1 on any FAIL. Warnings don't fail the run but must be reviewed.
"""
import argparse, json, pathlib, sys
from playwright.sync_api import sync_playwright

res = []
def rec(status, name, detail=""):
    res.append({"status": status, "test": name, "detail": detail})
    print(f"  {status:<4} {name}" + (f": {detail}" if detail else ""))
def ok(cond, name, detail=""): rec("PASS" if cond else "FAIL", name, detail)

def walk_scroll(page, shots, tag):
    n = page.evaluate("document.querySelectorAll('.scene').length")
    for i in range(n):
        page.evaluate(f"document.querySelectorAll('.scene')[{i}].scrollIntoView({{behavior:'instant'}})")
        page.wait_for_timeout(500)
        if shots: page.screenshot(path=str(shots / f"{tag}-scene{i:02d}.png"))
    return n

def axe(page, axe_src, label):
    if not page.evaluate("!!window.axe"): page.add_script_tag(content=axe_src)
    v = page.evaluate("""async () => (await axe.run(document, {runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations
        .map(v => ({id:v.id, impact:v.impact, nodes:v.nodes.slice(0,4).map(n => n.target.join(' '))}))""")
    serious = [x for x in v if x["impact"] in ("serious", "critical")]
    ok(not serious, f"axe {label}: serious/critical violations", "; ".join(f"{x['id']} → {x['nodes']}" for x in serious) or "none")
    minor = [x for x in v if x not in serious]
    if minor: rec("WARN", f"axe {label}: moderate/minor", "; ".join(f"{x['id']} → {x['nodes']}" for x in minor))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html"); ap.add_argument("--out", default="qa")
    g = ap.add_mutually_exclusive_group(); g.add_argument("--student", action="store_true"); g.add_argument("--instructor", action="store_true")
    ap.add_argument("--axe"); ap.add_argument("--chrome")
    a = ap.parse_args()
    url = pathlib.Path(a.html).resolve().as_uri()
    out = pathlib.Path(a.out); shots = out / "screens"; shots.mkdir(parents=True, exist_ok=True)
    axe_src = pathlib.Path(a.axe).read_text() if a.axe else None
    print(f"QA {a.html}")
    with sync_playwright() as p:
        b = p.chromium.launch(**({"executable_path": a.chrome} if a.chrome else {}))
        ctx = b.new_context(viewport={"width": 1440, "height": 900}); page = ctx.new_page()
        errs, reqs, warns = [], [], []
        page.on("console", lambda m: (errs if m.type == "error" else warns if m.type == "warning" else []).append(m.text))
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.on("request", lambda r: r.url.startswith(("file:", "data:", "blob:")) or reqs.append(r.url))
        page.goto(url); page.wait_for_timeout(2500)
        ok(page.evaluate("!!window.Lesson && Lesson.version === '2.0'"), "engine 2.0 loaded")
        page.screenshot(path=str(shots / "open-1440.png"))

        # scroll mode
        n = walk_scroll(page, shots, "scroll-1440")
        hidden = page.evaluate("[...document.querySelectorAll('[data-step]')].filter(e=>getComputedStyle(e).visibility==='hidden').length")
        ok(hidden == 0, "scroll mode: every step revealed after scrolling", f"{n} scenes, {hidden} still hidden")
        ids = page.evaluate("[...document.querySelectorAll('.scene')].map(s=>s.id)")
        ok(all(ids) and len(set(ids)) == len(ids), "every scene has a unique id", str([i for i in ids if not i]))

        # components
        for i in range(page.locator("form[data-component='check']").count()):
            f = page.locator("form[data-component='check']").nth(i)
            f.scroll_into_view_if_needed()
            keyed = f.locator("input[data-correct]").count() > 0
            wrong = f.locator("input[type=radio]:not([data-correct])").first
            wrong.check(force=True); f.locator("button[type=submit]").click(); page.wait_for_timeout(100)
            t = f.locator(".feedback").text_content()
            if keyed:
                ok("Not quite" in t and len(t) > 15, f"check #{i+1}: wrong answer gets explanatory feedback", t[:80])
                f.locator("input[data-correct]").first.check(force=True); f.locator("button[type=submit]").click(); page.wait_for_timeout(100)
                ok("Correct" in f.locator(".feedback").text_content(), f"check #{i+1}: right answer confirmed")
            else:
                ok("locked in" in t, f"check #{i+1}: instructor-held check acknowledges without grading", t[:80])
        for i in range(page.locator("[data-component='scenario']").count()):
            sc = page.locator("[data-component='scenario']").nth(i); sc.scroll_into_view_if_needed()
            steps = 0
            while sc.locator(".scn-end").count() == 0 and steps < 30:
                sc.locator(".scn-choices button").first.click(); steps += 1; page.wait_for_timeout(60)
            ok(sc.locator(".scn-end").count() == 1, f"scenario #{i+1}: first-choice path reaches an ending", f"{steps} choices")
            sc.locator(".scn-choices li:last-child button").click(); page.wait_for_timeout(60)
            ok(sc.locator(".scn-end").count() == 0 and sc.locator(".scn-path li").count() == 1, f"scenario #{i+1}: replay resets path")
        for i in range(page.locator("[data-component='flip']").count()):
            c = page.locator("[data-component='flip']").nth(i); c.scroll_into_view_if_needed()
            c.locator(".card-front").click(); page.wait_for_timeout(100)
            flipped = "is-flipped" in (c.get_attribute("class") or "")
            c.locator(".flip-back").click(); page.wait_for_timeout(100)
            ok(flipped and "is-flipped" not in (c.get_attribute("class") or ""), f"flip #{i+1}: flips and flips back")
        for i in range(page.locator("[data-component='peek']").count()):
            c = page.locator("[data-component='peek']").nth(i); c.scroll_into_view_if_needed()
            btn = c.locator("[data-action='peek']"); btn.click(); page.wait_for_timeout(80)
            ok(btn.get_attribute("aria-expanded") == "true", f"peek #{i+1}: opens")
            btn.click()
        unreg = [w for w in warns if "No component registered" in w]
        ok(not unreg, "every data-component has a registered init", "; ".join(unreg))

        if axe_src: axe(page, axe_src, "dark theme")
        else: rec("WARN", "axe not run", "pass --axe path/to/axe.min.js")
        page.keyboard.press("t"); page.wait_for_timeout(300)
        ok(page.evaluate("document.documentElement.dataset.theme") == "light", "T switches to light theme")
        walk_scroll(page, None, "")
        page.evaluate("window.scrollTo(0,0)"); page.wait_for_timeout(300)
        page.screenshot(path=str(shots / "open-1440-light.png"))
        if axe_src: axe(page, axe_src, "light theme")
        page.keyboard.press("t"); page.wait_for_timeout(200)

        # present mode at projector size
        page.set_viewport_size({"width": 1920, "height": 1080})
        page.evaluate("window.scrollTo(0,0)"); page.wait_for_timeout(300)
        page.locator("body").press("p"); page.wait_for_timeout(600)
        ok(page.evaluate("document.documentElement.classList.contains('is-presenting')"), "P enters present mode")
        ok(page.evaluate("Lesson.state.index") == 0, "present mode starts at the scene in view (first)")
        small, tall = [], []
        presses, last = 0, -1
        total = page.evaluate("Lesson.scenes.length")
        while presses < 400:
            idx = page.evaluate("Lesson.state.index")
            if idx != last:
                page.wait_for_timeout(700)
                page.screenshot(path=str(shots / f"present-1920-scene{idx:02d}.png"))
                hgt = page.evaluate("(i) => Lesson.scenes[i].getBoundingClientRect().height - (innerHeight - document.querySelector('.topbar').offsetHeight)", idx)
                if hgt > 2: tall.append(f"#{page.evaluate('(i)=>Lesson.scenes[i].id', idx)} +{round(hgt)}px")
                small += page.evaluate("""(i) => [...Lesson.scenes[i].querySelectorAll('h1,h2,h3,p,li,label,legend,button,td,th,figcaption,code,span,text')]
                    .filter(e => e.offsetParent !== null || e.tagName === 'text').filter(e => !e.closest('.sr-only,[hidden],[inert]') && (e.textContent||'').trim())
                    .map(e => [e.tagName + (e.className && e.className.baseVal === undefined ? '.' + e.className : ''), parseFloat(getComputedStyle(e).fontSize) * (e.tagName === 'text' ? (e.getScreenCTM ? e.getScreenCTM().a : 1) : 1)])
                    .filter(x => x[1] < 15.5).map(x => x[0] + ' ' + x[1].toFixed(1) + 'px')""", idx)
                last = idx
            if idx == total - 1 and page.evaluate("[...Lesson.scenes[Lesson.state.index].querySelectorAll('[data-step]')].every(e=>e.classList.contains('is-on'))"): break
            page.keyboard.press("ArrowRight"); presses += 1; page.wait_for_timeout(90)
        ok(page.evaluate("Lesson.state.index") == total - 1, "→ steps through every reveal to the last scene", f"{presses} presses")
        if tall: rec("WARN", "scenes taller than the screen in present mode at 1920×1080 (presenter scrolls; consider splitting)", ", ".join(tall))
        small = sorted(set(small))
        tiny = [s for s in small if float(s.split()[-1][:-2]) < 12]
        ok(not tiny, "no text below 12px at 1920×1080", "; ".join(tiny[:8]))
        if small: rec("WARN", "text below 16px at 1920×1080 (labels/metadata OK; body text is not)", "; ".join(small[:12]) + (" …" if len(small) > 12 else ""))
        for _ in range(presses + 5): page.keyboard.press("ArrowLeft"); page.wait_for_timeout(30)
        page.wait_for_timeout(300)
        ok(page.evaluate("Lesson.state.index") == 0, "← steps all the way back to the first scene")
        ok(page.evaluate("document.querySelectorAll('.is-presenting [data-step]:not(.is-on):not([inert])').length") == 0, "unrevealed steps are inert in present mode")
        radio = page.locator(".scene input[type=radio]").first
        if radio.count():
            sid = page.evaluate("(r) => Lesson.scenes.indexOf(r.closest('.scene'))", radio.element_handle())
            page.evaluate(f"Lesson.go({sid}, true)"); page.wait_for_timeout(600)
            radio.focus(); page.keyboard.press("ArrowRight"); page.keyboard.press("ArrowLeft"); page.wait_for_timeout(150)
            ok(page.evaluate("Lesson.state.index") == sid, "keyboard guard: arrows inside a radio group don't change scene")
        page.keyboard.press("Escape"); page.wait_for_timeout(300)
        ok(not page.evaluate("document.documentElement.classList.contains('is-presenting')"), "Esc leaves present mode")

        # builds
        if a.student:
            leak = page.evaluate("document.querySelectorAll('aside.notes,[data-instructor-only],[data-action=notes],.notes-drawer').length")
            ok(leak == 0, "student build: no notes or instructor-only elements in the DOM", f"{leak} found")
        if a.instructor:
            page.keyboard.press("n"); page.wait_for_timeout(200)
            ok(page.evaluate("!document.querySelector('.notes-drawer').hidden"), "instructor build: N opens the notes drawer")
            page.keyboard.press("Escape")

        # reflow
        for w, h in [(1024, 768), (820, 1180), (390, 844)]:
            page.set_viewport_size({"width": w, "height": h}); page.wait_for_timeout(300)
            over = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            ok(over <= 1, f"no horizontal scroll at {w}×{h}", f"overflow {over}px")
            if over > 1:
                culprits = page.evaluate("[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1 && !e.closest('svg')).slice(0,5).map(e=>e.tagName+'.'+e.className)")
                rec("INFO", f"widest elements at {w}px", str(culprits))
            page.evaluate("window.scrollTo(0,0)"); page.wait_for_timeout(200)
            page.screenshot(path=str(shots / f"open-{w}.png"))
        page.set_viewport_size({"width": 390, "height": 844}); walk_scroll(page, shots, "scroll-390")
        ok(not errs, "no console errors", "; ".join(errs[:3]))
        ok(not reqs, "no network requests", "; ".join(reqs[:3]))
        ctx.close()

        ctx2 = b.new_context(viewport={"width": 1280, "height": 800}, reduced_motion="reduce"); p2 = ctx2.new_page()
        p2.goto(url); p2.wait_for_timeout(350)
        op = p2.evaluate("getComputedStyle(document.querySelector('h1')).opacity")
        ok(op == "1", "reduced motion: first heading visible immediately", f"opacity {op}")
        ctx2.close(); b.close()

    fails = [r for r in res if r["status"] == "FAIL"]
    (out / "report.json").write_text(json.dumps(res, indent=2))
    md = [f"# Automated QA: {pathlib.Path(a.html).name}", "", "| Status | Test | Detail |", "|---|---|---|"]
    md += [f"| {r['status']} | {r['test']} | {r['detail'].replace('|', '/')} |" for r in res]
    md += ["", "Automated checks only. Manual keyboard, screen reader, zoom, forced colors and projector checks are separate."]
    (out / "report.md").write_text("\n".join(md))
    print(f"\n{len(fails)} FAIL, {sum(r['status']=='WARN' for r in res)} WARN → {out/'report.md'}  screenshots → {shots}")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
