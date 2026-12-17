# Presentation Engine Contract (engine 2.0)

One HTML page that works as a **scroll page** (review) and a **present mode** (live). Start from a copy of `examples/email-auth/<direction>.body.html`, replace the scenes, and assemble with `scripts/assemble.py`. Don't rewrite `assets/engine/core.js`; extend with tokens, direction or deck CSS, and `Lesson.register`.

## Page structure (body file)

```text
a.skip → #main
header.topbar
  a.brand · [direction progress: ol.constellation (Signal Map)] · span.spacer · [direction tools: X-ray button]
  button.tool[data-action=notes][hidden] · button.tool[data-action=theme] · button.tool[data-action=present]
  (optional) button.tool[data-action=fullscreen][hidden]
  span.progress-bar
aside.notes-drawer[hidden] > h2 + div.notes-body          (instructor build; stripped from student build)
div.present-hud[hidden] > span.count + key hints
[x-ray only] div.ruler
main#main
  section.scene#<scene-id>[aria-labelledby]  × N            (first is usually .hero#hero)
    aside.notes            (speaker notes for this scene; instructor build only)
    … content; elements with data-step="n" are reveal steps …
footer.credits            (Muzli references and font licenses)
```

`assemble.py` wraps it: `<html lang data-theme data-direction data-build>`, a Content-Security-Policy meta tag (`default-src 'none'`; inline styles and scripts only; `data:` fonts and images), embedded fonts, `core.css` → tokens override → `direction.css` → deck CSS, then `core.js` → `direction.js` → deck JS.

## Scenes and steps

- **Scene IDs.** Every `section.scene` has a unique `id`: the blueprint slide ID (`D02-SG03-SL04`), with `.1`, `.2` for splits, or `src-<n>` for a source slide number. Links to `#id` jump in either mode, and the URL hash follows the current scene.
- **Steps.** `data-step="n"` (n ≥ 1) marks a reveal step. Steps are accumulative.
  - **Scroll mode:** all of a scene's steps reveal (staggered) when the scene enters the viewport.
  - **Present mode:** they reveal one per key press. Unrevealed steps are `visibility:hidden` and `inert`.
- **Hand-off.** `data-until="n"` shows an element only before step n, in present mode. Scroll mode and print always show it. Use it for analogy hand-offs.
- **Companions.** `.companion` shows only in scroll mode. Use it for the spoken explanation async learners need.
- **Notes.** `aside.notes` is never displayed in the page. In the instructor build, `N` (or the Notes button) opens the drawer with the current scene's notes. In the student build, it is removed.

## Story scenes (pinned stage)

```html
<section class="scene story" id="journey" aria-labelledby="h-journey">
  <div class="story-grid">
    <figure class="story-stage" data-stage data-state="send" aria-label="…">
      <svg viewBox="…" role="img" aria-labelledby="d1"><desc id="d1">…</desc> … </svg>
      <figcaption class="stage-caption" aria-live="polite"></figcaption>
    </figure>
    <div class="story-steps">
      <header class="story-head"><p class="eyebrow">…</p><h2 id="h-journey">…</h2></header>
      <article class="story-step" data-step="1" data-state="send" data-caption="Short caption">…</article>
      …
    </div>
  </div>
</section>
```

- **Scroll mode:** the step crossing the middle of the viewport sets `data-state` on the stage and gets the `.is-active` class.
- **Present mode:** the last revealed step sets the state, and only that step shows, beside the stage.
- **Deck CSS:** draws each state, e.g. `[data-state="spf"] .ln-dns{…}`.
- **Caption:** the stage caption mirrors each step's `data-caption`.

## Modes and keys

| Key | Scroll mode | Present mode |
|---|---|---|
| `P` | Enter present mode at the scene in view | Exit to scroll mode at the current scene |
| → ↓ Space PageDown | Native scrolling | Next step, then the next scene (lands at step 0) |
| ← ↑ Shift+Space PageUp | Native scrolling | Previous step, then the previous scene (lands fully revealed) |
| Home / End | Native | First / last scene |
| `T` | Theme | Theme |
| `N` | Notes drawer (instructor build) | Notes drawer |
| `F` | Full screen (where allowed) | Full screen |
| `Esc` | Close notes | Close notes, else exit present mode |
| `X` (X-Ray direction) | Toggle annotations | Toggle annotations |

- **Presentation clickers:** these send PageDown/PageUp, which step like →/←.
- **Guards:**
  - No handling when Ctrl, Cmd, or Alt is held.
  - Nothing at all inside text inputs or `[contenteditable]`.
  - Arrows and Space never act inside inputs, selects, sliders, or `[data-native-keys]`.
  - Space and Enter on buttons, links, and summaries keep their native action.
- `?present=1` opens directly in present mode. `#scene-id` deep-links.

## Components

Declare a component with `data-component="name"` on its root. The engine boots every registered component, and each init returns `{ reset() }`. Built in: `check`, `prediction`, `classification`, `completion`, `toggle`, `flip`, `peek`, `scenario`. Markup for each is in `instructional-interactions.md`. Direction-specific components: `envelope` (Lab Shelf). An unregistered name logs a warning, which QA fails.

Custom (deck JS, loaded after the engine):

```js
(function () {
  var L = window.Lesson;
  L.register("subnet-explorer", function (root) {
    var range = root.querySelector("input[type=range]"), out = root.querySelector("output");
    function update() { /* validated logic; write results with textContent */ }
    range.addEventListener("input", update); update();
    return { reset: function () { range.value = range.defaultValue; update(); } };
  });
})();
```

## API (`window.Lesson`)

- **Properties:** `version` ("2.0"), `scenes` (array), `state` (`{ presenting, index }`), `reducedMotion`.
- **Methods:**
  - `go(i, revealAll)`, `next()`, `prev()`;
  - `present(bool)`, `setTheme('dark'|'light')`, `notes(bool?)`;
  - `register(name, init)`;
  - `el(tag, class, text)` (safe element builder).
- **Events.** `on(fn)` receives `(type, detail)`, where type is one of:
  - `ready`, `seen`, `scene`;
  - `steps` (`{scene, shown, total, last}`), `stage` (`{scene, state}`);
  - `present`, `theme`, `progress`;
  - `check`, `prediction`, `scenario`.

  Directions and decks hook into these, e.g. the constellation listens to `scene`.

## Builds

- `assemble.py --build both` (default) writes `<out>.html` (student) and `<out>-instructor.html`.
- **Student build:** strips `aside.notes`, any element with `data-instructor-only`, the Notes button, and the notes drawer. It then fails if any survive.
- **Instructor-held knowledge checks:** omit `data-correct` and `data-feedback` in the student build. Wrap the keyed version in `data-instructor-only`, or keep a separate deck body. The component then acknowledges without grading.

## Storage, network, packaging

- **Storage:** only the theme preference, in `localStorage` (inside try/catch). No learner responses, no IDs, nothing transmitted.
- **Network:** `assemble.py` refuses remote scripts, stylesheets, media, `@import`, `fetch`, XHR, WebSocket, and beacons. The CSP meta blocks them at runtime too. QA confirms zero requests. External `<a href>` links are fine (credits, sources).
- **Size:** about 290 KB per page with fonts embedded. Inline images as data URIs only when small. Otherwise ship a folder with relative paths, zipped.
- **Print:** prints every step revealed. Notes are not printed.
- **Fullscreen:** optional and never required. It may be blocked inside an LMS iframe, and the page still works.
