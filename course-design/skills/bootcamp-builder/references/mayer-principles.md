# Words, Pictures, and Narration: Multimedia Design

Use this for segment planning (D5), the presentation blueprint (V3), notes (V4), and recorded lectures (`hidoc-course-design.md` §6). Evidence tags are defined there too.

The principles are Richard E. Mayer's. The evidence and limits below come from his own freely available overview chapter, listed at the end. Applications are this skill's.

## §1 Two theories, two jobs

| | Multimedia learning (Mayer) | Cognitive load (Sweller and others) |
|---|---|---|
| Question | How do people learn from words and pictures together? | How should teaching work, given limited working memory? |
| Starting points | Separate visual and verbal channels, limited capacity in each, and active sense-making | Limited working memory, vast long-term memory, interacting elements |
| Terms | Extraneous, essential, generative processing | Extraneous and intrinsic load |
| Use it for | Building one slide, video, or page | Order, scaffolding, practice, labs |

They overlap on redundancy, modality, and keeping related things together, but don't always define them the same way. Use `cognitive-load-theory.md` to decide what learners process and when. Use this file to decide how each message is built.

## §2 Principles and their limits

**Cut what distracts**

| Principle | Do this | Limits |
|---|---|---|
| **Coherence** [R] | Remove images, sounds, and side stories that don't serve the objective, even interesting ones | A case that *carries* the concept isn't extra |
| **Signaling** [R] | Point to what matters: headings, arrows, highlighting, vocal stress | Works best on complex material, for beginners, and used sparingly |
| **Redundancy** [R/C] | Don't put the narration on screen beside a narrated graphic | The average effect is small. It can vanish or reverse with short key phrases, slow or learner-paced lessons, second-language learners, or no graphic. **Never** a reason to drop captions, transcripts, or alt text |
| **Spatial contiguity** [R] | Put each label next to the part it names | Matters most when the words and picture are both needed |
| **Temporal contiguity** [R] | Narrate while the matching visual is showing | Matters most in long or fast, system-paced lessons |

**Make hard material manageable**

| Principle | Do this | Limits |
|---|---|---|
| **Segmenting** [R] | Break complex explanations into parts the learner (or presenter) advances | The finding is about control over pacing, not a magic number of minutes |
| **Pre-training** [R] | Teach names and roles of the parts before the process | Little gain for experienced learners, simple material, or self-paced lessons |
| **Modality** [R/C] | Say the words for a graphic instead of printing them | Print can be better for technical terms, code, commands, numbers, second-language learners, and self-paced work. Follow long speech with text |

**Help learners make sense of it**

| Principle | Do this | Limits |
|---|---|---|
| **Multimedia** [R/C] | Pair words with a relevant picture when the idea has parts, space, or cause and effect | Decorative pictures don't help. Some ideas are clearest as a precise sentence |
| **Personalization** [R/C] | Use "you" and "we" in a conversational tone | May not help experienced learners or long lessons. Keep exam-style items in exam language |
| **Voice** [R/C] | Use a clear, appealing human voice | Effect depends on other social cues |
| **Embodiment** [R/C] | Gesture and point at what you're describing | A still photo of the speaker doesn't reliably help |
| **Generative activity** [R] | Ask learners to summarize, map, self-test, explain, or teach | Needs guidance, and must not be so demanding that it crowds out the content |

## §3 Rules to stop repeating

| Common rule | Better |
|---|---|
| "Attention runs out after 10-15 minutes" | Segment by idea and pacing need. Use 10 to 20 minutes per segment only as a planning default [H] |
| "Five bullets, eight words" | A density habit, not a finding. Adjust it [H] |
| "Never put sentences on slides" | Use full sentences for definitions, quotations, commands, procedures, and self-paced material |
| "Every slide needs a highlight" | Signal when there's something to point at |
| "Slides and notes must never overlap" | Avoid word-for-word duplication at the same moment. Key terms belong in both |
| "One visual per slide" | Use what the idea needs. Comparisons may need two; some slides need none |
| "Match each person's learning style" | No good evidence for it. Use words and pictures that complement each other, for everyone |

## §4 By context

**Live**
- The slide holds key terms and the visual. The explanation is spoken.
- Build complex diagrams in steps, leaving earlier parts up. Point while you talk.
- Keep the rule on screen while people practice.
- Explain, practice, give feedback, repeat.

**Asynchronous**
- A sparse live deck isn't enough. Every essential spoken point needs a learner-facing version: captioned narration, an explanation panel, or a reading companion.
- Give learners steps they control, with back, replay, and reset. No auto-advance.
- Put feedback on every check.
- Don't paste speaker notes onto slides. Notes are written for the instructor; companions are written for the learner.

**Reference material** (cheat sheets, tables)
- Density is fine. It's for lookup, not projection.
- Group consistently, with headings people would search for.
- Keep it in view during practice unless the activity is recall.

**Worked examples**
- Put each reason beside its step. Reveal in order and keep earlier steps visible.
- Follow with a similar problem (`cognitive-load-theory.md` §5).

**Interactive visuals**
- Let learners change one thing at a time unless the comparison is the point.
- Show the result at once, in words as well as color.
- State what the model leaves out.
- Provide a static or text equivalent.

## §5 Starting points for projected slides [H]

- One main idea. If the title needs "and", consider two slides.
- Text readable from the back row. If it doesn't fit, split it or move it to a handout. Don't shrink it.
- A few short phrases plus the visual the idea needs.
- About one to three minutes per content slide, longer for examples and practice.

**Analogies:** show the familiar picture and the technical one side by side, highlight matching parts together, and finish on the technical one alone (`conceptual-explanations-and-analogies.md` §7).

## §6 Segment template

1. **Objectives:** one to three, with IDs and demand
2. **Pre-training,** if needed
3. **Explanation** built on the principles above
4. **Worked example, then practice,** fading for procedures
5. **Check** in the format that gives the best evidence
6. **Feedback and bridge** to the next segment

## §7 Visual kinds for the blueprint

- `diagram`: elements, relationships, and what's highlighted at each step
- `annotated-screenshot`: tool, state, callouts
- `code`: language and lines highlighted per step
- `comparison-table`: dimensions by options
- `sequence`: numbered steps
- `chart`: data source and the one takeaway
- `illustration`: only when it carries meaning
- `none`: statement or question slide

Anything that carries information needs alt text or a long description.

## Public sources

- Richard E. Mayer, *Research-Based Principles for Designing Multimedia Instruction* (hosted by the University of New Hampshire): https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf
- Short summaries: Dartmouth https://services.dartmouth.edu/TDClient/1806/Portal/KB/PrintArticle?ID=171655 and University of Melbourne https://fbe.unimelb.edu.au/wcla/resources/blended-and-online-learning/multimedia-learning-theory-mlt
- Deans for Impact, *The Science of Learning*, 2nd ed. (learning styles, pairing words and visuals): https://www.deansforimpact.org/files/assets/thescienceoflearning2nded.pdf
