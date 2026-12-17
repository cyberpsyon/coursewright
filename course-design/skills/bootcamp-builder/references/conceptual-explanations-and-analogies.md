# Conceptual Explanations and Analogies

**Purpose.** Help learners build accurate mental models they can use elsewhere. The goal is to make hard ideas understandable while keeping the precision that real work and exams require. An analogy is one route there, not the aim.

**Path:** first intuition → accurate model → technical precision → independent reasoning → real application.

Use at learner analysis and sequencing (D1, D3), blueprint authoring (V3), notes and activities (V4), misconception items (V5), and QA (V8). Evidence tags are defined in `hidoc-course-design.md`.

---

## §1 What the evidence supports

| Approach | Tag | What to take from it |
|---|---|---|
| Analogies | [R/C] | They help when the teacher spells out which part matches which, says where the match fails, and heads off wrong conclusions (Deans for Impact) |
| Spontaneous transfer | [R] | Learners often miss a useful parallel they've already studied, so point it out (Gick & Holyoak, described in Gentner and colleagues' open papers) |
| Comparing two cases | [R] | Novices who compared two cases did better than those who studied the same cases separately, and more support for the comparison raised transfer (Gentner, Loewenstein & Thompson, 2003) |
| Visual support for analogies | [R/C] | Aligned pictures, imagery, and gesture help people follow a comparison. Classroom analogies can also overload working memory, at least in children (Richland and colleagues) |
| Self-explanation; asking "why is this true?" | [R/C] | Moderate usefulness, with limited testing in real courses (Dunlosky et al., 2013) |
| Practice testing and spacing | [R] | The two techniques rated most useful in the same review |
| Predict, observe, explain | [H] | A good way to expose a wrong model |
| Naming and refuting a misconception | [H] | State it, say why it's wrong, give the right model |
| Teach-back; the "Feynman technique" | [H] | Popular ways to find gaps. Pair them with feedback, and don't call them validated theories |

---

## §2 Explanation stages

Choose the stages you need. A simple fact may need only stage 4. A core model may use all seven across a segment.

| Stage | Do | Watch for |
|---|---|---|
| **1. Connect** | Name what learners already know that helps. Check it quickly | Don't assume shared culture or background |
| **2. Build intuition** | Use plain language, a concrete case, a picture, or an analogy, whichever is cheapest | A demo or diagram is often better than an analogy |
| **3. Map** | If you use an analogy, say what matches what, and why | Surface resemblance isn't enough |
| **4. Get precise** | Give the formal term, definition, mechanism, and the field's own representation | Learners need the words used in documents, jobs, and exams |
| **5. Set limits** | Say where the simple version breaks. Refute likely misconceptions | Do it before the wrong idea settles |
| **6. Apply** | Move into a real example, problem, or lab | Let the analogy go |
| **7. Retrieve and transfer** | Explain in their own words, predict a change, find the flaw, solve a new case | **Always give feedback.** Unchecked explanations can cement errors |

---

## §3 Choosing a strategy

| Strategy | Best for |
|---|---|
| Plain language | A new term or idea |
| Analogy | An unfamiliar *structure* that matches a familiar one |
| Concrete example | Making an abstraction visible |
| Non-example | Marking the edge of a concept ("encoding isn't encryption") |
| Comparison | Ideas learners confuse (authentication and authorization) |
| Visual | Space, structure, flow |
| Worked example | Procedures and calculations |
| Causal explanation | Why something happens |
| Self-explanation or "why" questions | Deepening partial understanding |
| Predict, observe, explain | Testing a mental model |
| Teach-back | Finding gaps |
| Authentic scenario | Application and transfer |

**Decide in this order, and stop when the answer is clear:**
1. **What does the objective ask for?** Recall: plain language plus retrieval. Mechanism: cause plus picture. Procedure: worked example plus practice. Distinction: comparison plus non-examples. Judgment: scenario.
2. **Is the difficulty in the structure or the steps?** Analogies help with structure. For steps and calculations, use worked examples.
3. **What do learners know?** Beginners gain from an intuitive way in. Experienced people usually want the technical version, a comparison, and a real case.
4. **Is there a source everyone in this group knows?** If you'd have to teach the source or add several caveats, explain the idea directly.
5. **Which mistakes are likely?** Choose a strategy that confronts them.
6. **How is it delivered?** Live: speak the mapping and point. Asynchronous: write the mapping down.
7. **Is one strategy enough?** Usually yes. Each extra one costs attention.

---

## §4 Working with the other references

- **Load** (`cognitive-load-theory.md`): a good analogy lets beginners handle a new structure as a few familiar chunks. A poor one is extra content. Drop it as skill grows.
- **Visuals** (`mayer-principles.md`): align source and target, highlight matching parts together, narrate while pointing.
- **Demand** (`blooms-reference.md`): a great explanation never replaces practice at the target level.
- **Sessions** (`session-design.md`): plan where a model is introduced, revisited, and retired.
- **Audience** (`learning-experience-design.md`): the learner profiles decide what counts as familiar.

---

## §5 Analogy standards

| Check | Question |
|---|---|
| Familiar | Does *this* group really know the source? |
| Structural | Do the important relationships match? |
| Accurate | Is the mechanism preserved? |
| Efficient | Is it easier than the idea itself? |
| Relevant | Does it serve the objective? |
| Limited | Where does it break? |
| Safe | What wrong idea could it plant? |
| Inclusive | Does it avoid assumptions about culture, money, region, or sport? |
| Transferable | Does it lead to real application? |

Revise or drop any analogy that fails.

**Writing rules**
- **Plain idea, then term:** "Someone has to vouch that a public key really belongs to who it claims. That system of vouching is Public Key Infrastructure (PKI)." For practitioners, lead with the term.
- **Weave it in** as the idea arrives. Don't tack on "it's like..." afterward.
- **One scenario per concept,** followed through, unless accuracy needs two.
- **Say the limit out loud** when it matters.
- **Retire it.** Later explanations should run on technical vocabulary.

### Example: confidentiality, integrity, availability

Use a school records office. **Confidentiality:** only people entitled to a student's grades can read them. **Integrity:** nobody can quietly change a C to an A, and real changes are logged. **Availability:** the transcript can be produced when it's needed. *Limits:* in IT, integrity is enforced with hashes, signatures, and access control; availability includes surviving attacks; authentication is related but separate.

### Example: public-key operations need two sources

| Operation | Key | Mapping |
|---|---|---|
| Encrypt to someone | Recipient's **public** | Anyone can drop a letter through the mail slot |
| Decrypt | Recipient's **private** | Only the owner can open the box |
| Sign | Signer's **private** | Pressing a seal only you own |
| Verify | Signer's **public** | Comparing it with your published seal |
| Authenticate | Proof of holding the private key, plus a certificate tying the public key to an identity | Owning the seal, and a registry listing it under your name |

*Limits:* "signing is encrypting with the private key" loosely fits textbook RSA but not ECDSA. Real systems are hybrid: public-key methods protect or agree a symmetric session key.

---

## §6 Analogy registry

Keep analogies you actually use in the blueprint's `analogy_registry` (`presentation-blueprint.md`).

| Field | Content |
|---|---|
| `id` | `AN-01` |
| `target_concept`, `objective_ids` | What it explains |
| `source_domain`, `audience` | The familiar thing, and for whom |
| `description` | One or two sentences |
| `mapping` | List of `{ "source", "target", "relation" }` |
| `limitations`, `misconceptions` | Where it breaks; what to pre-empt |
| `technical_explanation` | The precise version learners move to |
| `callbacks` | Segments that return to it |
| `transfer_activity` | The item that takes it into real work |
| `status` | `active` or `retired`, with the segment |

Don't use one source for two unrelated targets. `check_blueprint.py` warns about that.

---

## §7 Notes, slides, and interactive versions

- **The slide is the anchor:** term, short phrases, diagram. The explanation lives in notes (live), a learner companion (asynchronous), or an interaction.
- **Notes** should read well aloud: full sentences, plain first where needed, mapping and limit stated, a transition, and a "watch for" cue. Length follows the idea.
- **Voice** is neutral unless the user asks for their own (SKILL.md, Voice handling).
- **Interactive options,** only when they improve understanding or practice:
  - build the diagram in the order you explain it
  - familiar picture beside technical picture, matching parts highlighted together
  - adjustable values that show cause and effect
  - predict, then observe, then explain
  - example and non-example sorting; find the misconception
  - fade out the familiar picture and keep the technical one
  - self-explanation prompts with model answers

---

## §8 Worked decisions

These show how to decide. They aren't a curriculum. Recheck technical facts before using them.

### A. DNS resolution: analogy with a full mapping
- **Objective:** explain how a recursive resolver finds a name that isn't cached.
- **Intuition:** you ask an assistant to find someone in a huge organization. Reception says "ask Engineering". Engineering says "ask the Networks team". Networks knows. The assistant tells you and remembers for a while.
- **Mapping:** you → stub resolver · assistant → recursive resolver · reception → root servers · Engineering → top-level-domain servers · Networks → authoritative server · "remembers" → caching for the TTL · "ask them" → referral
- **Precise version:** the stub queries the resolver. On a cache miss, the resolver asks root, TLD, and authoritative servers in turn, returns the answer, and caches it.
- **Limits:** your device doesn't normally contact the root. Cached referrals let later lookups skip steps. "The internet's phone book" hides delegation, so avoid it for this objective.
- **Transfer:** "A site moved to a new address ten minutes ago. Some users still reach the old server. Why, and what decides when that ends?"

### B. Encapsulation: analogy, then retired
- **Objective:** describe which headers change at each hop.
- **Mapping:** letter → application data · envelope with department → transport header · box with building address → IP header · courier's slip for the next depot → Ethernet frame. Each depot replaces the slip; the building address stays.
- **Precise version:** a router removes the incoming frame and builds a new one. Source and destination IP addresses normally stay, and the TTL drops by one.
- **Limits:** NAT rewrites IP addresses. Learners often think MAC addresses persist end to end, and the depot slip targets exactly that.
- **Transfer:** "A capture past the router shows a new source MAC and the same source IP. Is something wrong?"

### C. Subnetting: no analogy
- **Objective:** given an address and prefix, find the network, broadcast, and usable range.
- **Decision:** the difficulty is arithmetic, not structure. Streets and houses don't show bit boundaries, so learners would have to learn the story *and* the method. Use a worked example, then a completion problem, then practice, with a reference box in view.
- **Method:** block size = 256 minus the mask value in the interesting octet → network = start of the block holding the host → broadcast = next block minus 1 → usable = 2^(host bits) minus 2
- **Misconceptions:** rounding to the nearest block; treating the network address as usable; assuming .255 is always the broadcast.
- **Transfer:** "Host .77 changes from /26 to /27. What changes?" (The network stays .64. The broadcast moves from .127 to .95.)

### D. Cloud shared responsibility: comparison first
- **Objective:** given a service model, say what the customer still manages.
- **Strategy:** a table of layers by service model. A housing analogy (own, rent, hotel) is optional and assumes local housing norms, so prefer the table for diverse groups.
- **Misconception:** "With SaaS, the provider handles all security." Customers still manage their data, identities, and access settings. Confirm the split in the provider's current documentation.
- **Transfer:** "Files leaked through a public link a user created. Which control failed, and who owned it?"

### E. Least privilege and policy evaluation: analogy, then a procedure
- **Intuition:** a staff badge opens only the doors your job needs, only on your shift. A contractor gets a temporary badge.
- **Switch:** badges can't show how overlapping policies combine. Teach that directly: denied by default, an explicit allow is needed, and an explicit deny wins (AWS-style; check the platform you teach).
- **Transfer:** "One policy allows every storage action. Another denies deletion. Can this role delete?"

### F. Defense in depth: fix a popular analogy
- The castle with a moat suggests a strong wall and trusted insiders. If you use it, say that controls also apply inside.
- A layered diagram with an attack path, where one control stops it and another detects it, works better.
- **Transfer:** "Phishing captured a password. Which layers can still limit the damage?"

### G. Outside tech: opportunity cost (economics)
- **Objective:** identify the opportunity cost of a choice.
- **Strategy:** concrete example plus non-example. No analogy needed, because everyone already makes choices.
- **Example:** you can work a shift for $90 or attend a free concert. The concert's opportunity cost is the $90 (setting aside the effort of working). **Non-example:** the $15 you'd spend on dinner either way.
- **Misconception:** adding up *all* the alternatives instead of taking the best one given up.
- **Transfer:** "A clinic uses a room it already owns for storage. Is the room free?"

---

## §9 Explanation QA

- [ ] Explanations fit what learners already know, neither over their heads nor beneath them.
- [ ] Plain versions keep the essential technical meaning.
- [ ] Each analogy has a recorded mapping and limits, and misleading ones are gone.
- [ ] Learners end on the technical representation.
- [ ] Terms arrive at the right point and stay consistent.
- [ ] The strategy matches the objective's demand.
- [ ] Self-explanation and teach-back include feedback or a model answer.
- [ ] Application goes beyond the examples shown.
- [ ] Visuals support the idea without distorting it.

## Public sources

- Deans for Impact, *The Science of Learning*, 2nd ed.: https://www.deansforimpact.org/files/assets/thescienceoflearning2nded.pdf
- Gentner, Loewenstein & Thompson (2003), abstract: https://www.kellogg.northwestern.edu/academics-research/research/detail/2003/learning-and-transfer-a-general-role-for-analogical-encoding
- Gentner and colleagues on why people miss useful parallels (open paper citing Gick & Holyoak, 1980): https://escholarship.org/content/qt75d3z32s/qt75d3z32s.pdf
- Richland, Zur & Holyoak (2007), news release: https://www.eurekalert.org/news-releases/743133 · *Visual Support for Instructional Analogy*, open paper: https://escholarship.org/uc/item/1vh2w7kw
- Dunlosky et al. (2013), abstract: https://www.psychologicalscience.org/journals/pspi/1529100612453266/
