# Accessibility Requirements

Target **WCAG 2.2 Level AA** where applicable; **WCAG 2.1 AA is the legal floor** for public colleges (DOJ ADA Title II rule; compliance Apr 26, 2027 for entities with population ≥ 50,000, Apr 26, 2028 for smaller entities and special districts). Report 2.1 AA failures as legal-risk items and 2.2-only criteria (focus not obscured, 24×24 px target size, dragging alternatives, consistent help, accessible authentication) as best practice. **Never claim conformance** without adequate evaluation, including manual testing. Engine 2.0. Organized by WCAG's four principles: perceivable, operable, understandable, robust (https://www.w3.org/TR/WCAG22/). The template implements the items marked ⚙. You must still author the rest correctly.

## Perceivable

- Text alternatives: `alt` on informative images, describing content *and function in context*; `alt=""` on decorative ones. For assessment images, describe what's needed without giving away the answer.
- SVG diagrams: `role="img"` + `<title>` + `<desc>` (`aria-labelledby`), or a visible caption plus a long description for complex diagrams. Essential diagram information is also available as text (caption, companion, or table).
- Contrast: ≥ 4.5:1 for normal text; ≥ 3:1 for large text, UI components, focus indicators, and meaningful graphics. ⚙ default tokens pass. **Re-check after brand changes.**
- Never color alone: correct/incorrect states use text and symbols (⚙ "✓ Correct answer" / "✗ Your choice"); diagram states use labels or patterns.
- Media: captions and transcripts for audio and video. No autoplay with sound.
- Reflow and zoom: ⚙ the scroll page reflows to one column below ~900px (story stages stack and pin above their steps); in present mode a tall scene scrolls inside the frame rather than clipping. No horizontal page scrolling at 390px (QA checks this).
- Text spacing: don't fix heights on text containers; allow user overrides.

## Operable

- ⚙ Everything works by keyboard; visible buttons mirror every shortcut (Present, Theme, Notes, X-ray, scene links); no keyboard traps; `Esc` closes the notes drawer, then leaves present mode. A skip link goes to `#main`.
- ⚙ Shortcuts are ignored inside inputs, selects, text areas, sliders, and `[data-native-keys]` regions. Space and Enter activate focused buttons natively. Shortcuts use no modifier keys, and Ctrl/Cmd/Alt combos are never intercepted (WCAG 2.1.4: shortcuts only act when focus is not in a control, and visible equivalents exist).
- ⚙ Visible focus indicator (3px, high-contrast) on every focusable element. Don't remove outlines in custom CSS.
- ⚙ Logical focus order. In present mode unrevealed steps are `visibility:hidden` + `inert`, so they're not focusable or announced; flip-card faces swap `inert` and move focus; jumping to a scene focuses its heading.
- No time limits on checks. No auto-advance. Timer is presenter-only and opt-in.
- Target size: ≥ 24×24 CSS px everywhere (⚙ components and top-bar tools are 36–44px). Don't shrink them.
- Drag-and-drop never required: provide select- or button-based alternatives (⚙ classification).
- Motion: ⚙ `prefers-reduced-motion` removes transitions, animation delays, and decorative loops; nothing essential depends on motion. Decorative loops never sit behind reading text.
- Descriptive link text (never "click here").

## Understandable

- ⚙ `<html lang>` set; set `lang` on passages in another language.
- Plain language; expand acronyms on first use per scene where learners need them; consistent terminology.
- Inclusive language and diverse, respectful representation.
- Consistent navigation and controls across scenes (⚙). One direction per course keeps the look predictable across days.
- Feedback messages explain what happened and how to proceed (⚙ status regions; you write the content).
- Form controls have visible labels (`<label for>` or wrapping label); groups use `fieldset` + `legend`.

## Robust

- Semantic HTML first: `main`, `nav`, `section`, headings (one `h1` for the deck, `h2` per slide), lists, tables with `th scope`, `button` for actions, `a` for navigation. ARIA only when semantics are insufficient. Never add `role="button"` to a div when `<button>` works.
- ⚙ Live regions: component status regions (`.feedback`, sim verdict, scenario stage, story caption) are polite. Don't add more chatter.
- ⚙ Unrevealed present-mode steps and handed-off panels are removed from the accessibility tree (`inert`). Decorative SVG (halftone, traffic, ruler, build lines) is `aria-hidden`.
- Themes: ⚙ both dark and light token sets pass AA; QA runs axe in each. Re-check after any token override.
- Valid, well-formed markup. Unique `id`s (QA via axe `duplicate-id`). Name every `<input type=radio>` group per question.

## Testing: automated ≠ manual

| Automated (scripts/check_presentation.py, `--axe`) | Manual (do and report honestly) |
|---|---|
| axe-core WCAG A/AA in both themes, horizontal overflow at 1024/820/390, present-mode stepping, keyboard guard, inert future steps, reduced-motion visibility, projector type size | Keyboard-only walk-through of every interaction; screen reader spot check (VoiceOver, NVDA, or Narrator) on representative scenes; 200% zoom and 320px-wide reflow; reduced-motion setting; Windows High Contrast / forced colors; real projector or a washed-out display simulation |

Report which were done. If manual screen reader testing wasn't possible in the environment, say so and list it as a remaining check.
