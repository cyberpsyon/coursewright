# Cognitive Load and Learning UX for HTML Presentations

Self-contained essentials so this skill works on its own. Public sources are listed at the end. Tags: [R] research-supported, [C] context-dependent, [H] heuristic, [T] technical.

## The governing idea

Working memory for *new* information is limited; what counts as "a lot" depends on the learner's prior knowledge [R]. Design goal: **remove extraneous load** (effort caused by presentation and interface) and **keep the productive difficulty** of the content itself. The interface should be effortless and the thinking shouldn't be. Remove friction from the interface, never from the thinking. Nothing here measures load. These are design-risk judgments.

## Scene design

| Effect | In an HTML scene |
|---|---|
| Split attention [R] | Labels on diagrams; the explanation next to the step; address table *inside* the topology scene; acronyms expanded inline. Information that must be combined belongs together in space and time |
| Redundancy [R] | Don't put the presenter's script on screen. Do keep accessibility text (alt, captions, companions). Those are user-controlled and serve access. Re-showing content later (spaced review) isn't redundancy |
| Transient information [R] | Accumulative reveals by default; a persistent reference panel on practice scenes (e.g., the sim's verdict rows stay visible while learners change inputs); no content that disappears before learners can use it, except deliberate retrieval |
| Modality [R/C] | Live: diagram + spoken explanation. Async: the explanation must also exist as text (companion) or captioned narration |
| Coherence [R] | Cut decorative media, ambient animation, "fun facts" unrelated to the objective |
| Signaling [R/C] | Outline the current step, highlight the active code line. Only when there's something to direct attention to |
| Segmenting and pacing [R/C] | Presenter-paced reveals live; learner-paced in scroll mode, with free back-navigation and reset |
| Pre-training [R/C] | Introduce component names before the process scene that uses them |
| Worked examples [R] | Reveal steps with reasons, follow with a similar problem or completion exercise. Fade for fluent learners (expertise reversal) |
| Expertise reversal [R] | Make refreshers optional (`details.expand`) and worked examples skippable. Don't force experts through basics |

## Explanations and analogies [R/C]

Good explanations move learners from intuition to an accurate model, technical precision, and application. An analogy helps when its source is genuinely familiar to the audience and its *relationships* map onto the target (Gentner's structure-mapping theory). Learners often fail to notice or map an analogy without explicit support (Gick & Holyoak), and classroom analogies benefit from visual alignment and gesture (Richland, Zur & Holyoak, 2007). So show both representations aligned, reveal corresponding parts together, say what maps to what, state where it breaks, and end on the technical representation. An unfamiliar or caveat-heavy analogy *adds* load. For procedures and calculations, a worked example usually beats an analogy. For experienced audiences, direct technical explanation is usually faster (expertise reversal). Self-explanation prompts need a model answer or feedback.

## Progressive disclosure: benefit vs risk

Reveals control how many elements are met at once. But **if earlier elements vanish, learners must hold them in memory**. That's transient-information load. Default: earlier steps remain visible (optionally dimmed but legible). Replace-style reveals only for deliberate retrieval ("cover it, recall it"). Never hide essential information behind hover, or behind clicks learners must discover without reason.

## Interface load [H]

- Few controls, always in the same place, labeled with words. The interface should disappear.
- One manipulable variable at a time unless the comparison is the point.
- Motion only to show change, sequence, or causation. Never two unrelated things moving at once. Honor reduced-motion settings.
- Predictable navigation: forward completes reveals before advancing; back reverses; direct jumps land at a clean state.

## Usability heuristics applied (from Nielsen's ten heuristics) [H]

Visibility of status (counter, progress, section label, feedback on every action) · match the real world (plain words, real tasks) · user control and freedom (back, reset, retry, Esc closes) · consistency (one design system) · error prevention (constrained inputs, clear labels) · recognition over recall (persistent references, except in retrieval tasks) · flexibility (shortcuts *and* buttons; skippable refreshers) · minimalist design · error recovery (feedback explains how to fix) · help (key hints on the top-bar buttons and the present-mode HUD).

## Engagement ≠ learning [C]

A deck with many interactions isn't thereby effective . Judge each scene by whether it supports understanding, performance, accessibility, and learner independence.

## Live vs asynchronous

| | Present mode (live) | Scroll mode (async / after class) |
|---|---|---|
| Pacing | Presenter advances reveals one step at a time | Learner scrolls freely; each scene reveals as it enters view |
| Explanation | Spoken by presenter | **Must exist as text**: `.companion` blocks (shown only in scroll mode), or a linked reading companion or transcript |
| Checks | Class commits, presenter checks on cue | Learner checks and gets explanatory feedback; retry and reset |
| Notes | Instructor build only, in the notes drawer (`N`) | Never in the student build |

A sparse live deck is not sufficient for asynchronous learners. Write learner-facing companions. Don't copy speaker notes wholesale (they're instructor cues).

## Scroll page specifics [H]

- A scroll page invites skimming. Keep each scene's headline a full claim, so a skimmer still gets the argument.
- Motion budget per scene: one reveal sequence and at most one state change at a time. Decorative motion only in the hero.
- Pinned stages: keep step copy short (one idea per step) so the diagram and its text stay together on screen (split attention).
- Long scenes in present mode: if QA warns a scene is taller than the screen, split it rather than making the presenter scroll mid-explanation.

## Public sources

- Cognitive load: Sweller, van Merriënboer & Paas (2019), open access, https://link.springer.com/article/10.1007/s10648-019-09465-5
- Multimedia: Mayer, research-based principles (PDF hosted by UNH), https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf
- Mayer's principles, short list: https://u.osu.edu/multimedialearning/?p=11
