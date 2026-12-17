# Cognitive Load: Design Decisions

Cognitive load theory (CLT) is the work of John Sweller and many colleagues. This file turns its public research base into design decisions. The open-access review by Sweller, van Merriënboer & Paas (2019) is the main source; others are listed at the end. Evidence tags are defined in `hidoc-course-design.md`.

**Inputs.** Use the learner baseline from the learner analysis (`hidoc-course-design.md` §1). Don't run it again here.

**Limit.** You can't measure someone's cognitive load by looking at a slide. Every judgment here predicts where learners with a given baseline may struggle. Errors, questions, and completion data are the real evidence.

**Governing rule.** Strip out effort that comes from poor design. Then set the remaining difficulty so it fits these learners. That sometimes means making the task harder.

---

## §1 How memory shapes design

| Finding | What to do about it |
|---|---|
| **Working memory holds little new information, briefly** [R] | Count how many *new, connected* things a task asks this learner to hold. If it's many, split or sequence them. Don't turn this into a rule about numbers of bullets |
| **Long-term memory is vast, and stored knowledge arrives as chunks** [R] | Aim for durable knowledge. Finishing an activity doesn't prove anything was learned |
| **Practice makes component skills cheap** [R] | Drill the foundations that later tasks lean on. If learners keep dropping the last step of a procedure, the early steps may not be fluent yet |
| **Difficulty depends on the learner as well as the task** [R] | Never label a task hard or easy in the abstract. Judge it for the stated baseline |
| **Interacting elements create load** [R] | One port number can be learned alone. Subnetting needs binary, mask, boundaries, and block size at once. List the parts of every high-value task (§3) |
| **Academic and technical knowledge needs teaching** [C] | Don't expect beginners to discover it efficiently. Give explicit guidance, then practice and feedback |

This is why experts misjudge beginners. The expert sees one familiar pattern; the beginner is juggling every piece of it. Trying harder doesn't fix that. Sequencing, pre-training, and practice do.

---

## §2 Two kinds of load

- **Intrinsic load** comes from the material itself, relative to what the learner knows [R]. You change it by changing what's taught, in what order, or by building the learner's knowledge first.
- **Extraneous load** comes from how the material is presented and what the task makes learners do [R]. Hunting for a label, decoding vague lab steps, and reading text while someone recites it are examples.
- **The goal decides which is which** [C]. A network diagram is essential in a routing lesson and clutter in a lesson on password policy.
- **They draw on the same limited capacity** [R]. Cutting extraneous load frees room for richer tasks.

**About "germane load".** Older accounts treated it as a third load added to the other two. The 2019 review describes it as working memory being directed to the intrinsic material, which adds nothing to the total. In this skill, don't budget germane load as a separate amount.

---

## §3 Set the right difficulty

### Procedure for any high-value task
1. Have someone who does the task well perform it while talking through every step. Write down the steps they skip over.
2. List the parts that must be held in mind together. Mark each one as already known, needs pre-training, or must be learned in context.
3. Draw the dependency map: what has to come before what.
4. Choose a strategy from the table.
5. Decide when to make it harder again, once the parts are fluent.

### Strategies

| Strategy | Use when | Example | Watch for |
|---|---|---|---|
| **Pre-teach terms and parts** [R] | New vocabulary would compete with the main idea | Define *tag*, *trunk*, and *access port* before explaining VLAN trunking | Teach only what the next lesson uses |
| **Pre-teach the tool** [C] | Learners can't yet operate the software the task needs | Practice spreadsheet filters on a ten-row list before the budgeting case | Tool skill can become a hidden assessment |
| **Isolate, then combine** [R] | The whole overloads learners even when well presented | Place value, then what a mask marks, then block size, then full subnetting | Plan the recombination, or learners keep the pieces and miss the whole |
| **Lend a piece** [C] | One element can be supplied for now | Give a powers-of-two table, then remove it | Schedule the removal |
| **Build forward or backward** [C] | Steps run in a fixed order | Learners do step 1, then 1-2; or finish the last step of a nearly complete job, then the last two | Interactions between steps can get lost |
| **Accumulate** [C] | The skill grows over days | Each day's lab repeats earlier steps and adds one | Trim the early steps once fluent |
| **Simplify the conditions** [C] | The whole only makes sense as a whole | Full troubleshooting process on a two-device network with one fault, then larger ones | Keep the process intact |
| **Narrow the focus** [H] | The whole task is needed but one aspect is new | "Today I'm only checking rule order, not syntax" | Say it out loud and in the prompt |
| **Vary and interleave** [R/C] | Learners can do each type alone but mix them up | Shuffle scenarios that call for SSH, SFTP, and HTTPS | Varied practice raises load. Start with blocked practice for new, complex material, then mix |
| **Match support to expertise** [R] | Always | See §6 | |

### Example dependency chain [C]
Place value and binary → IPv4 address structure → what a mask marks → prefix and dotted mask → block size → network, broadcast, usable range → design scenarios → troubleshooting. A working administrator may need only a three-minute check on the first few links. A career changer needs each one taught and practiced. Use the diagnostic to decide.

---

## §4 Remove wasted effort

| Problem | Fix | Exceptions |
|---|---|---|
| **Split attention** [R]: learners must combine two sources that sit apart | Put labels on the diagram, instructions beside the step, and the address table on the topology | Integrate only what can't be understood separately. Don't merge everything |
| **Redundancy** [R]: the same content arrives twice at once, or extra detail competes with the point | Don't read slides aloud. Cut interesting detail that doesn't serve the goal | What's redundant for an expert can be necessary for a beginner. Repeating something *later* is spaced review, not redundancy. **Never** remove captions, transcripts, or alt text on these grounds |
| **Vanishing information** [R]: speech, animation, or a past slide is gone when it's needed | Keep the rule on screen during practice; break up and let learners pause video; post a written version | Hiding something on purpose for retrieval practice is fine |
| **Overloaded eyes** [R]: learners read text and study a picture together | Explain the picture aloud while pointing to it | Long or technical speech vanishes too, so follow up in writing |
| **Bad timing** [C]: the explanation and the thing explained are minutes apart | Narrate during the demo; hand out station instructions at the station | |
| **Shifting terms** [H] | One term per concept. Introduce synonyms once, on purpose, if the field uses them | |
| **Needless navigation** [H] | Put what's used together in one view | |
| **Decoration** [R] | Drop images, motion, and sound that don't teach | |

**Main risk by medium [C]**

| Medium | Biggest risk | First move |
|---|---|---|
| Live teaching | Reading slides, long stretches without practice | Sparse anchors, build diagrams in steps, alternate explaining and doing |
| Asynchronous | Nobody there to clear up confusion | Learner-paced pieces, written or captioned explanations, self-checks with feedback |
| Interactive HTML | Controls and hidden content | See §7 |
| Software demos | Tiny text, fast steps, narration out of sync | Zoom, pause, ask for a prediction, post a written step list |
| Labs | Setup trouble and vague directions | See §8 |

---

## §5 Worked examples and guided practice

For beginners learning complex material, studying full solutions beats solving the same problems unaided [R]. The advantage shrinks and can reverse as skill grows. Watching the instructor solve two problems and then facing eight alone isn't the same thing. Learners need solutions they can study, paired with practice.

| Technique | What it is | When |
|---|---|---|
| **Worked example** [R] | A complete solution with the reason for each step | First contact with a multi-step skill |
| **Example-problem pair** [C] | One example, then a near-identical problem straight away | Default for procedures |
| **Completion problem** [R] | A partly solved problem to finish | The jump to solving alone is too big |
| **Fading** [R] | Remove support a step at a time | Accuracy is rising |
| **Self-explanation prompt** [R/C] | "Why does this step follow?" with a model answer | Learners know enough to answer. Don't ask them to explain what hasn't been taught |
| **Open-goal problem** [R/C] | "Work out everything you can about this network" instead of one target | A bounded, safe space to explore |

**Default progression for procedures and analysis:** prerequisites → full example → reasons at key steps → partly completed example → learner fills the gaps → guided practice with feedback → independent work → new conditions and transfer. Skip it for simple recall.

Learners can copy steps without grasping them. Make the reasoning visible and check for it.

---

## §6 Support that fades with expertise

Guidance that helps beginners can slow experienced learners [R]. Expertise is narrow: a seasoned Windows administrator can be new to cloud permissions.

**For mixed groups**
- Open with a 3 to 5 item diagnostic that picks a path and isn't graded.
- Make refreshers optional: pre-work, a handout, or a collapsible panel.
- Offer two tiers of practice for the same objective, such as a completion problem and a full one.
- Layer hints: a nudge, then part of the step, then the step.
- Let people skip examples: "If you can already do this, go to the challenge."
- Give early finishers a transfer task on the same objective.

Don't march experienced people through basics, and don't assume basics without evidence.

---

## §7 Load in interactive presentations

| Choice | Guidance |
|---|---|
| Step-by-step reveals [R/C] | Add elements in order and **keep earlier ones visible**. Removing them creates vanishing information |
| Live pacing [C] | The presenter advances. No timers or auto-advance |
| Review pacing [R/C] | The learner moves freely, pauses, goes back, and can see everything |
| Diagrams [C] | Build in stages, mark the current part, end with the whole |
| Persistent references [C] | If step 4 needs the result of step 2, show both |
| Motion [H] | One moving thing at a time, and only to show change or sequence |
| Hidden content [H/T] | Nothing essential behind hover or hunting. That's extra load and an accessibility failure |
| Controls [H] | Few, labeled, and the same everywhere |
| Interactions [C] | Each one serves an objective: predict, compare, manipulate, explain, practice, retrieve, apply. Static is fine |

---

## §8 Load in labs

A lab should test the skill, not the learner's ability to decode the lab. Separate the thinking you want from the friction you don't: finding the console, missing credentials, unclear names.

Every lab needs [C/T]:
1. **Starting state** the learner can confirm ("You should see three machines: ...").
2. **Tool practice first,** on something trivial, if the tool is new.
3. **Setup kept apart** from the learning task, or pre-built.
4. **Instructions beside the expected result,** with copyable commands.
5. **Reference material on the same page** as the step that uses it.
6. **A success check per step** and what to do if it fails.
7. **Checkpoints** where people usually go wrong.
8. **A way back:** snapshot, reset script, or known-good file.
9. **A statement of what's being assessed.**
10. **A time box and a fallback,** such as provided output to analyze if the environment is down.

---

## §9 Load-risk rubric

Rate each row low, moderate, or high risk **for this audience**. These are design judgments, not measurements.

| Dimension | Warning sign | Fix |
|---|---|---|
| Prerequisites | Uses a term or skill not yet taught or checked | Pre-train, refresh, or reorder |
| Interacting parts | Many new things at once | Isolate then combine; simplify conditions; lend a piece |
| Sequence | A concept appears before its introduction | Follow the dependency map |
| Scaffolding | One demo, then a hard independent task | Add completion and guided practice; remove it for experts |
| Visual density | Text competes with the picture | Split the slide, build it up, or move detail to a handout |
| Split attention | Eyes jump between two places | Integrate, or drop one source |
| Redundancy | Speech repeats the screen | Cut one; keep text for later. Keep accessibility equivalents |
| Vanishing information | The rule isn't visible during practice | Persistent reference; cumulative reveals |
| Navigation | Switching tabs, files, or distant slides | One view |
| Interaction burden | Learners are learning the controls | Fewer, consistent controls; or a static slide |
| Terminology | Two names for one thing | Term list; define acronyms inline |
| Assessment wording | Backstory, tricks, double negatives | Simplify; one objective per item |

---

## §10 Checklist

**Plan**
- [ ] Dependency map exists and the sequence follows it.
- [ ] High-value tasks have a parts list for the stated baseline, and each objective cluster has a strategy from §3.
- [ ] Terms, tools, and component skills are taught before they're needed. Mixing starts after initial fluency.

**Segment and slides**
- [ ] One to three related objectives, with practice early and often.
- [ ] The rule needed for practice is visible during practice.
- [ ] Labels sit on what they describe. Slide text isn't recited. Complex diagrams build up and end whole.

**Notes and examples**
- [ ] Plain words before the term; acronyms expanded once; likely errors flagged.
- [ ] Spoken explanations that matter also exist in writing.
- [ ] Every worked step has been re-checked, sits beside its reason, and is followed by a similar or partly completed problem.

**Interactive and labs**
- [ ] Reveals are cumulative; nothing essential depends on hover; review mode shows everything.
- [ ] Labs meet all ten points in §8.

**Final**
- [ ] The §9 rubric was run per segment. Each high risk is fixed or accepted with a reason.
- [ ] Nothing claims to have measured cognitive load.

**Teach learners to manage load too** [C]. The 2019 review reports that learners shown how to reorganize poor materials themselves did better on recall and transfer. A two-minute tip ("If the slide and I say the same thing, look at the diagram", "If you're stuck, find a worked example") is cheap. It doesn't excuse poor design.

---

## Public sources

- Sweller, van Merriënboer & Paas (2019), *Cognitive Architecture and Instructional Design: 20 Years Later*, open access: https://link.springer.com/article/10.1007/s10648-019-09465-5
- NSW Centre for Education Statistics and Evaluation, literature review, *Cognitive load theory: Research that teachers really need to understand*: https://education.nsw.gov.au/about-us/education-data-and-research/cese/publications/literature-reviews/cognitive-load-theory.html
- NSW CESE, practical guide with classroom examples: https://education.nsw.gov.au/about-us/education-data-and-research/cese/publications/practical-guides-for-educators/cognitive-load-theory-in-practice.html
- Deans for Impact, *The Science of Learning*, 2nd ed. (worked examples, blocked then interleaved practice, spacing, feedback): https://www.deansforimpact.org/files/assets/thescienceoflearning2nded.pdf
- Mayer, research-based principles for multimedia instruction (coherence, segmenting, pre-training, modality): https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf
