# Visual Design System (engine 2.0)

The system is **fixed**: tokens, type, motion, components, and three design directions. Each deck picks a direction and fills it. It does not invent a new look. Muzli is used per build only to refresh a scene pattern the system doesn't cover yet (`muzli-design-workflow.md`). Tags: [H] heuristic, [T] technical requirement.

## Theme tokens [T]

These are the default theme. They live in `assets/engine/core.css`. Swap them for your own brand (below).

| Token | Dark (default) | Light | Role |
|---|---|---|---|
| `--bg` | `#070c14` | `#f5f6f7` | Page |
| `--surface` / `-2` / `-3` | `#0d1421` / `#111827` / `#172033` | `#fff` / `#eceef1` / `#e2e6ec` | Panels, controls, raised panels |
| `--ink` | `#e2e8f0` | `#0b1220` | Text |
| `--ink-muted` | `#8892a4` (6.2:1) | `#4a5568` | Secondary text |
| `--accent` | `#25c2a0` (8.7:1) | `#0b7a63` | Focus, current step, correct, primary actions |
| `--warn` | `#f59e0b` | `#9a5b00` | Caution, X-ray annotations |
| `--danger` / `--danger-text` | `#ef4444` / `#f87171` | `#c0262d` / `#b3222a` | Threat, incorrect, blocked |
| `--info` | `#60a5fa` | `#1d5fbf` | Neutral information (monitor-only states) |

Fonts: **Fraunces** (display, 600, plus italic for one emphasized word), **IBM Plex Sans** (body 400/500/600), **JetBrains Mono** (labels, code, data). All are SIL OFL and embedded by `assemble.py`.

- **Theme:** dark is the default, and `T` or the button switches to light. Both themes must pass contrast. A washed-out room projector may need light, so tell presenters about `T`.
- **Another brand:** read its colors from its live site or logo (or ask). Write a `--tokens brand.css` override for both `:root` and `[data-theme="light"]`. Run Muzli `check_palette` with the brand colors, then axe in both themes.
- **Semantic color is a contract.** Accent means current or correct. Danger means threat or wrong. Warn means caution. Info means neutral or monitor-only. Never swap them. Color never carries meaning alone: pair it with text, a ✓/✗ symbol, or position.
- **On the "AI look" flag:** dark navy with one bright accent is a look AI tools keep making. The default theme is meant to be replaced by your own brand. If you keep it, avoid the generic version: no neon glow on everything, no gradient blobs, no glassmorphism.

## The three directions

Each direction is built on two or three named Muzli references. It takes each reference's **signature** (the one idea people remember) and gives it an instructional meaning. Credits go in the page footer and the conversion report.

### Signal Map (default)
- **References:**
  - SYBIOSME, *Halftone & 3D Scrollytelling* (me.muz.li/sybiosme): a pinned scene that transforms as you scroll, and a halftone reveal.
  - *Constellations of Progress*: progress drawn as a constellation that lights up node by node.
  - Juice Lab, *SentinelX SOC dashboard* (me.muz.li/juicelab-design): a dark surface with live teal traffic paths.
- **Instructional meaning:** follow one thing (a packet, a request, a message, an attacker) through a system. A **pinned story diagram** changes state as each step scrolls past, or as the presenter presses →. The top bar's constellation shows where you are in the lesson.
- **Best for:** network flows, protocols, request lifecycles, kill chains, incident timelines, cloud architectures, and any process with stations.
- **Signature pieces:** a halftone reveal and slow animated traffic paths in the hero (decorative, `aria-hidden`, and stopped under reduced motion); `.story` scenes; a recap drawn as connected dots.

### Lab Shelf
- **References:**
  - Jungik Lee, *Interaction Library* (library.jjangik.kr, me.muz.li/jjangik): each interaction is a notebook on a shelf, named by its verb. Pull one out and try it.
  - Jonatan Robin, *A Pretty Cool Interactive Desk* (jonatanrobin.com): one object scene on a single bold color field, with springy, tactile response.
- **Instructional meaning:** the lesson is a set of things you **do**. Each scene is a notebook named by its learner action (Open, Flip, Tune, Predict, Decide, Keep). The hero shelf is the table of contents.
- **Best for:** labs, practice-heavy sessions, onboarding, security awareness for general staff, and audiences who need warmth more than gravity.
- **Signature pieces:** a full teal hero field with spine links that spring out (overshoot easing); notebook pages with a stitched binding and a tab label; flip cards; the envelope peek.

### X-Ray
- **References:**
  - metic., *Take a Closer Look* (metic.studio, me.muz.li/metic-studio): an X-ray mode that exposes the measurements behind every element, and a hero that builds itself from lines to grid to type.
  - *Grids returns as an interactive lesson* (via Mindsparkle Mag): a numbered episode index on heavy rules, with run times.
- **Instructional meaning:** "look closer." `X` toggles an annotation layer that labels what each part of an artifact is and which control or check reads it. The chapter index gives each scene a number and minutes.
- **Best for:** email headers, logs, packet captures, configs, policies, code, certificates, and any artifact learners must inspect and interpret.
- **Signature pieces:**
  - A ruler gutter with a live scroll readout.
  - A hero that draws itself.
  - `data-xr="label"` annotations on any element, and `.xr-note` lines inside artifact cards.
  - Heavy 6px rules.

**Choosing:** match the direction to what the deck is mostly about. Use one direction per course for a consistent look. Don't mix directions inside one page. Instead, borrow a component (story, flip, X-ray notes) into the chosen direction and style it with that direction's tokens.

## Typography [T/H]

- **Scale:** headings use `clamp()`: h1 2.6–5.4rem (heroes larger), h2 1.9–3.1rem, h3 1.2–1.5rem. Body is 1.0625rem with a line length of about 62ch or less.
- **Present mode** raises the root size with the screen (about 19–22px at 1920 wide), so every rem-based size scales for projection. QA warns below 16px and fails below 12px at 1920×1080.
- **Headlines state the idea** ("An email has two return addresses."), not the topic ("Email headers").
- **Mono** is for labels, eyebrows, data, code, and anything copied character-exact. Never use mono for paragraphs.
- Left-align text. Never use all-caps body text. Eyebrows and labels may be uppercase mono.

## Motion system [T/H]

- **Tokens:**
  - `--ease-out` (`cubic-bezier(.16,1,.3,1)`) for reveals.
  - `--ease-spring` (`cubic-bezier(.34,1.56,.64,1)`) for tactile responses: flips, spines, packet moves.
  - `--dur` .5s.
- **Allowed motion:**
  - Step reveals (rise plus fade, staggered by `--i`).
  - State changes in diagrams (a packet moves, a link goes live).
  - Feedback bumps.
  - Hero entrance, once.
  - Slow decorative traffic only in the hero, never behind reading text.
- **Not allowed:** two unrelated things moving at once, looping motion near body text, parallax that moves text, scroll-jacking, or timed reveals.
- `prefers-reduced-motion`: the engine collapses durations and delays to zero, and directions stop decorative loops. QA checks that the first heading is visible immediately.

## Layout by scene purpose

| Purpose | Pattern | Notes |
|---|---|---|
| Orientation / hero | `.hero` (direction-styled) | Title states the question; one-line promise; links into the scenes |
| Process / flow / system | `.story` with `[data-stage]` SVG + `.story-step[data-step][data-state]` | Pinned diagram in scroll mode; one step at a time in present mode |
| Artifact inspection | `.split` with an artifact card (`.msg`) + X-ray notes | Labels sit on the artifact (spatial contiguity) |
| Compare 2–3 things | `.cols` / `.cards` (flip) / `toggle` | Same dimensions in the same order; side by side when both are needed at once |
| Cause and effect | `.sim` (controls left, verdict right) | Results written as text; validated logic |
| Retrieval | `form.check` | One question per scene, with rationale on every option |
| Decision | `.scenario` | Path breadcrumb; several endings; replay |
| Synthesis | `.recap` + `.ticket` | Three takeaways and a retrieval prompt |

Keep consistency without sameness. Vary composition by purpose, and keep the grid, type, and color constant.

## Diagrams (inline SVG)

- `viewBox`-based, `role="img"` with `<desc>`, and essential content also stated in text (step copy, caption, or companion).
- Labels sit on or next to their elements, never over a line. Give SVG text `paint-order:stroke` with a surface-colored stroke (the Signal Map direction does this).
- Rendered labels should be about 15px or more at 1920 wide. Arrows mean flow or causation only.
- Use token colors only (`var(--accent)` and so on) so both themes work.
- State-driven pictures: give the stage `data-stage` and its states in the deck CSS (`[data-state="spf"] .ln-dns{…}`), as in `examples/email-auth/deck.css`.

## Anti-patterns

- Rounded cards wall to wall, dashboard layouts for non-dashboard content, or icon and badge confetti.
- Gradient blobs, glassmorphism, or neon glow as decoration.
- The same layout on every scene.
- A picture of the topic's name (a lock for security, a rocket for launch) as the hero idea.
- Centered paragraphs. Titles that eat the scene. Decorative motion near text.
