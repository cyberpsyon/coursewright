# Instructional Interactions Library

Every interaction answers one question: **what does the learner do that moves them toward the objective?** Learner actions are observe, predict, compare, manipulate, explain, practice, retrieve, apply. If none applies, use a static scene. There is no interaction quota. Tags: [R] research-supported, [C] context-dependent, [H] heuristic, [T] technical.

## Library

| Pattern | Learner action | Use when | Avoid when | Engine 2.0 |
|---|---|---|---|---|
| **Progressive reveal** | observe | Content has an order or would overload at once [R/C: segmenting, transient-information tradeoff] | Items are independent and short (a reveal just adds clicks) | `data-step` |
| **Pinned story diagram** | observe, predict | A process moves through stations (packet path, DNS resolution, TLS handshake, kill chain, request lifecycle) | The sequence isn't the point | `.story` + `[data-stage]` + `data-state` steps |
| **Step-built diagram** | observe, compare | A system's parts and relationships matter | Readable at a glance | SVG groups with `data-step` |
| **Annotated artifact (X-ray)** | observe, explain | Learners must read a real artifact (headers, logs, configs, code, certs) | The artifact is irrelevant to the objective | `.msg` + `.xr-note`, `data-xr` (X-Ray direction) |
| **Comparison toggle** | compare | Related things differ on the same dimensions | Both must be seen at once (use columns or flip cards) | `data-component="toggle"` |
| **Flip cards** | retrieve, compare | Question on the front, explanation on the back; learners commit before turning | Content is essential to read now (show it) | `data-component="flip"` |
| **Peek** | observe | One hidden layer to uncover (inside the envelope, behind the login page) | It hides essential info without reason | `data-component="peek"` (Lab Shelf: `envelope`) |
| **Adjustable parameter / live simulation** | manipulate, predict | Cause and effect is the concept (DMARC verdicts, prefix length → hosts, cost under stated assumptions) | Learners can't yet interpret the output | Custom via `Lesson.register` (example: `examples/email-auth/deck.js`) |
| **Prediction prompt** | predict | Committing before seeing the outcome sharpens attention | No basis to predict | `data-component="prediction"` |
| **Branching scenario** | apply | Decisions with realistic consequences (phishing response, incident handling, risk treatment) | One linear right answer (use a check) | `data-component="scenario"` (JSON nodes) |
| **Classification** | practice, retrieve | Differentiating confusable categories | Categories not yet taught | `data-component="classification"` (select-based) |
| **Worked-example reveal** | observe, explain | Procedural or analytic skills [R: worked-example effect] | Learners are fluent (expertise reversal) | `data-step` per step with its reason |
| **Completion exercise** | practice | Faded example: learner fills missing steps [R] | The full problem is appropriate | `data-component="completion"` |
| **Knowledge check** | retrieve | Retrieval with explanatory feedback | Trivia unrelated to the objective | `data-component="check"` |
| **Expandable explanation** | explain | Optional depth for mixed cohorts | Essential for everyone | `<details class="expand">` |

## Explanations and analogies in the browser

Source: the blueprint's `explanation` fields and `analogy_registry` when present. Otherwise the slide's own explanation. Translate an explanation into a visual or interaction **only** when that improves comprehension, observation, reasoning, retrieval, or application. Don't convert every analogy into an interaction, and never change the explanation's meaning.

| Pattern | Build | Learner action |
|---|---|---|
| **Analogy mapping (side by side)** | Two columns (`.cols` or `.split`): familiar left, technical right. Each corresponding pair shares the same `data-step`, so both halves reveal **together**. Each item names what it maps to in words, not just by color or position. In Signal Map, the story stage can carry the analogy labels in one state and the technical labels in the next | observe, compare |
| **Hand-off to the technical model** | Put `data-until="n"` on the analogy panel. At step n (present mode) it's removed and the technical panel remains (scroll mode and print keep both). State the analogy's limit in that final step | observe, explain |
| **Progressive mental-model build** | Diagram groups with `data-step` in the order the explanation flows | observe |
| **Example vs non-example** | `grid-2` with "Is" / "Is not" columns, or a classification component sorting cases into example and non-example | compare, retrieve |
| **Spot the misconception** | Knowledge check whose options are *explanations*. Feedback names the misconception and restates the correct model | retrieve, explain |
| **Predict → observe → explain** | Prediction component (its `[data-outcome]`), then a self-explanation prompt in `details.expand` with a model answer | predict, explain |
| **Self-explanation with feedback** | Prompt + `details.expand` model answer (or completion inputs). Never an unchecked free-text box | explain |
| **Cause and effect** | Custom adjustable-parameter interaction with validated logic and results written as text | manipulate |

If the source deck uses an analogy that is technically misleading, flag it in the conversion report (don't silently rewrite it). Suggest the corrected mapping or a direct explanation.

## Selection rules

1. Start from the slide's **purpose** and **objective**, not from the pattern list.
2. Prefer the **least interactive** design that achieves the purpose.
3. Every interactive scene needs a **text or static equivalent** of its key insight (caption, companion, table).
4. **Validate simulations** against the real concept: re-derive every value it computes, test boundary inputs, and label simplifications ("ignores /31 point-to-point links"). An interaction that is technically wrong is worse than none.
5. Keep earlier states visible when learners must integrate them (accumulative reveals; side-by-side over toggles when comparison needs both).
6. **Presenter control by default:** no auto-advance, no timed reveals, answers shown only on explicit action.
7. **Reset** is available for every stateful component. Navigation doesn't reset unrelated components.

## Markup patterns (engine 2.0)

Copy working markup from `examples/email-auth/*.body.html`. Status regions use `role="status"` / `aria-live="polite"`. Never write dynamic values with `innerHTML`.

**Knowledge check** (rationale on every option; `data-correct` marks the key):
```html
<form class="check" data-component="check">
  <fieldset><legend>Stem…</legend>
    <label class="choice"><input type="radio" name="q1" value="a" data-feedback="Why this distractor is tempting and wrong."><span>…</span></label>
    <label class="choice"><input type="radio" name="q1" value="b" data-correct data-feedback="Why this is right."><span>…</span></label>
  </fieldset>
  <div class="check-actions"><button class="btn" type="submit">Check answer</button><button class="btn ghost" type="reset">Reset</button></div>
  <p class="feedback" role="status" aria-live="polite"></p>
</form>
```
Instructor-held: in the student build, omit `data-correct` and `data-feedback`. The component then says "Answer locked in."

**Branching scenario** (state machine in JSON; `tone` = good | bad | ok colors the path chips and endings):
```html
<div class="scenario" data-component="scenario">
  <ol class="scn-path" aria-label="Your path so far"></ol>
  <div class="scn-stage" aria-live="polite"></div>
  <script type="application/json">{"start":"s0","nodes":{
    "s0":{"text":"Situation…","evidence":"Optional mono block (headers, log lines)","choices":[{"label":"Do X","short":"did X","tone":"bad","to":"bad"},{"label":"Do Y","to":"s1"}]},
    "bad":{"end":true,"tone":"bad","title":"Consequence headline","text":"What happened and why; debrief question."}}}</script>
</div>
```
Every ending explains *why* (challenge → choice → consequence). Give the scenario at least one recoverable mid-path choice and at least three endings.

**Prediction:**
```html
<div class="prediction" data-component="prediction">
  <fieldset><legend>What happens when…?</legend>
    <label class="choice"><input type="radio" name="p1" value="a"><span>…</span></label> …</fieldset>
  <button class="btn" type="button" data-action="commit">Lock in prediction</button> <button class="btn ghost" type="button" data-action="reset">Reset</button>
  <p class="feedback" role="status" aria-live="polite"></p>
  <div data-outcome hidden><h3>What actually happens</h3><p>…</p></div>
</div>
```

**Classification** (no drag required):
```html
<div class="classify" data-component="classification">
  <div class="classify-item" data-answer="preventive" data-hint="Does it stop the event, or detect it?">
    <label for="c1">Firewall rule blocking port 23</label>
    <select id="c1"><option value="">Choose…</option><option value="preventive">Preventive</option><option value="detective">Detective</option></select>
    <span class="result" aria-live="polite"></span>
  </div>
  <button class="btn" type="button" data-action="check">Check</button> <button class="btn ghost" type="button" data-action="reset">Reset</button>
  <p class="feedback" role="status" aria-live="polite"></p>
</div>
```

**Completion:** `div.completion[data-component=completion]` holding `<label>` + `<input id data-answer="value|alternate">` (+ optional `span.result`), and `[data-action=check]`, optional `[data-action=solution]`, `[data-action=reset]`, `.feedback`. Comparison ignores case and extra spaces.

**Comparison toggle:**
```html
<div class="toggle" data-component="toggle">
  <div class="toggle-group" role="group" aria-label="Compare"><button type="button" aria-pressed="true" data-target="p-tcp">TCP</button><button type="button" aria-pressed="false" data-target="p-udp">UDP</button></div>
  <div id="p-tcp">…</div><div id="p-udp" hidden>…</div>
</div>
```

**Flip card:**
```html
<div class="card" data-component="flip">
  <button class="card-face card-front" type="button" aria-expanded="false"><span class="card-name">SPF</span><span class="card-q">Question it answers</span><span class="card-hint">Flip ↻</span></button>
  <div class="card-face card-back" inert><span class="card-name">SPF</span><p>How it works.</p><p class="card-foot">What it checks</p></div>
</div>
```
The engine adds the "Flip back" button and moves focus between faces.

**Peek:** `div[data-component=peek]` containing `button[data-action=peek][aria-controls=ID][data-open-label="Hide"]` and the hidden region `#ID`.

**Story stage:** see `presentation-engine.md` §Story scenes. Each step carries `data-state` and `data-caption`. The deck CSS draws the states.

**Live simulation (custom):** native controls (`fieldset.seg` radio groups, `input[type=range]` with a visible label and `<output>`), a verdict panel with `aria-live="polite"`, and results written as text rows (`.verdict-row[data-ok]`) plus a plain-language explanation. Re-derive every computed result by hand and test boundary inputs (see the DMARC truth table in `examples/email-auth/deck.js`). Label simplifications.

## Illustrative ideas (not requirements)

- **Networking:** encapsulation and decapsulation step-through; packet path across a routed topology with the routing-table entry highlighted at each hop; prefix slider (mask, block size, usable hosts); VLAN membership toggle on a switch diagram; DNS resolution sequence (stub → recursive → root → TLD → authoritative).
- **Cloud:** shared-responsibility comparison toggle by service model; classify services by category; Region → AZ → data center build; load balancer + autoscaling step-through; cost comparison with **explicit assumptions** shown on the scene.
- **Security:** authentication vs authorization comparison; asymmetric encryption vs signing step-through (keys used per operation shown explicitly); defense-in-depth layers build; control-type classification; incident-response branching scenario; likelihood × impact risk matrix with a decision.
