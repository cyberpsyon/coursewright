# Quality Assurance and Acceptance Criteria (engine 2.0)

Use real browser rendering: `scripts/check_presentation.py` with Playwright, your own inspection of its screenshots, and the user's browser tools when available. Code reading alone is not QA. Fix defects before delivery and report what remains. **Never report a test you didn't run.** Keep automated accessibility checks separate from manual evaluation. Section tags give the QM (7th ed.) and OSCQR 4.0 standard numbers each block supports, so lesson QA lines up with a course-architect course review; they're not a QM review.

## Run

```bash
python3 scripts/assemble.py deck.body.html --direction signal-map --title "…" --css deck.css --js deck.js --out build/name
python3 scripts/check_presentation.py build/name.html --out qa/student --student --axe node_modules/axe-core/axe.min.js
python3 scripts/check_presentation.py build/name-instructor.html --out qa/instructor --instructor
```

- **axe-core:** install with `npm install axe-core` if the registry is reachable. Otherwise skip `--axe` and say so.
- **Runtime:** a full run takes one to two minutes per build. Run them one at a time with a generous timeout.
- **Output:** `report.md` and `report.json`, plus `screens/`:
  - scroll-mode scenes at 1440 and 390;
  - the opening screen at 1440 (dark and light), 1024, 820 and 390;
  - every present-mode scene at 1920×1080.

  Open the screenshots and look at them.

**FAIL** blocks delivery. **WARN** needs a decision: small labels (eyebrows, diagram tags) at about 14–15px are acceptable, body text is not. A scene taller than the screen in present mode should usually be split.

## What the script checks

| Area | Checks |
|---|---|
| Load | Engine 2.0 present; zero console errors; zero network requests; every `data-component` registered |
| Scroll mode | Every scene reveals all its steps when scrolled into view; unique scene IDs |
| Components | Check: wrong answer gives explanatory feedback, right answer is confirmed (or instructor-held acknowledgement). Scenario: the first-choice path reaches an ending, and replay resets. Flip flips and flips back. Peek opens |
| Themes | `T` switches; axe serious/critical = 0 in dark **and** light; moderate/minor listed |
| Present mode | `P` enters at the scene in view; → reaches the last step of the last scene; ← returns to the first; unrevealed steps are inert; arrows inside a radio group don't change scene; `Esc` exits. Screenshots at 1920×1080. Warns for scenes taller than the screen. Type size: FAIL below 12px, WARN below about 15.5px |
| Builds | `--student`: no `aside.notes`, `[data-instructor-only]`, Notes button or drawer in the DOM. `--instructor`: `N` opens the notes drawer |
| Reflow | No horizontal scroll at 1024×768, 820×1180, 390×844 (lists the widest elements on failure) |
| Motion | With reduced motion, the first heading is visible immediately |

## Acceptance criteria

### Content fidelity *(QM 4.3, 4.4 · OSCQR 33)*
- [ ] Every source slide mapped in the conversion report; no unlogged omissions.
- [ ] Facts, numbers, commands, code, terminology, citations, and answers match the source exactly.
- [ ] **Simulations re-verified by hand:** every combination of inputs (or every boundary, for ranges) checked against an independent derivation. Write the truth table in the QA report. Simplifications labeled.
- [ ] Flagged technical concerns listed, not silently changed.

### Instructional *(QM 2.4, 4.1, 5.1, 5.2 · OSCQR 30, 47)*
- [ ] Each scene has one purpose; each interaction names its learner action and objective.
- [ ] Reveals are accumulative where integration is needed.
- [ ] Checks: one question, plausible distractors, a rationale on every option.
- [ ] Scenarios: realistic stakes, at least one recoverable mid-path choice, endings explain why.
- [ ] Scroll mode is self-sufficient for async learners (companions wherever the explanation was spoken).
- [ ] Analogy visuals: corresponding parts reveal together and are labeled in words; the limit is stated; the scene ends on the technical model.

### Visual and motion *(QM 8.2, 8.6 · OSCQR 17, 18, 22, 27, 28)*
- [ ] Direction applied consistently; credits present for every Muzli reference used.
- [ ] Present mode legible at 1920×1080 (body ≈ 19px or more; labels 14px or more); no clipped content.
- [ ] Contrast AA in both themes (axe, plus spot-checking custom SVG colors by hand).
- [ ] No horizontal page scroll at any tested size; phone and tablet screenshots read well.
- [ ] Diagram labels clear of lines and shapes; the current state is visibly different.
- [ ] Motion only shows change, sequence, or cause; reduced motion respected.

### Interactive *(QM 6.2, 8.1, 8.6 · OSCQR 16, 29)*
- [ ] Present mode: forward through every step to the end and back (script); Home/End; deep links `#scene-id`; `?present=1`.
- [ ] Every custom interaction exercised in every state (unanswered, correct, incorrect, reset; each sim input combination).
- [ ] Feedback is announced (status regions) and understandable without color.
- [ ] Console errors: zero. Network requests: zero.

### Accessibility *(QM 8.3–8.5 · OSCQR 34–37; WCAG 2.1 AA floor, 2.2 AA target)*
- [ ] axe serious/critical = 0 in both themes (automated).
- [ ] Manual keyboard-only pass of every interaction (done, or listed as remaining).
- [ ] Screen reader spot check (done, or listed as remaining).
- [ ] 200% zoom, forced colors, real projector (done, or listed as remaining).

### Builds and security
- [ ] The student build passes `--student`; the instructor build passes `--instructor`.
- [ ] `assemble.py` network guard passed; no trackers, remote fonts, credentials, or personal data; no `innerHTML` with dynamic data.
- [ ] Opens from `file://` offline.

## QA report template (`qa-report.md`)

```markdown
# QA report: <deck>
Date · Engine 2.0 · Direction · Builds tested · Browser + version · axe-core version

## Automated (scripts/check_presentation.py)
<paste report.md tables for each build>

## Simulation verification
| Inputs | Expected (derived by hand) | Page shows | ✓ |

## Manual
| Check | Done? | Result / notes |
| Keyboard-only walkthrough | yes/no | … |
| Screen reader | no (not available in environment) | remaining |

## Defects found and fixed
## Remaining limitations
```
