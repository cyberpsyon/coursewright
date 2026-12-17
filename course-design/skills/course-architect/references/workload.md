# Student Workload Estimation (CA-9.9)

Run automatically in Build and Assess. Show the assumptions every time: the numbers are estimates.

## §1 Target

Federal credit hour (34 CFR 600.2): ~1 h of instruction + ~2 h of out-of-class work per credit per week across a ~15-week semester → **≈ 3 h per credit per week**, scaled to term length:

| Credits | 16-wk | 8-wk | 5-wk | Weekly target formula |
|---|---|---|---|---|
| 3 | ≈ 9 h | ≈ 17–18 h | ≈ 27 h | `credits × 3 × (15 / weeks_in_term)` |
| 4 (lab) | ≈ 12 h | ≈ 22 h | ≈ 36 h | same; lab hours count |

Contact-hour (workforce / CE) courses: use the stated contact hours as the in-class part and plan 1–2 h independent work per contact hour unless the program states otherwise. Balance [H]: about one third taking in material and two thirds using it (activities, assessments). Flag a week at **>115% of target** (overload) or **<60%** (thin), and any week-to-week jump **>40%** (spike).

## §2 Default rates (from the public Course Workload Estimator by Betsy Barre, Allen Brown, and Justin Esarey; adjust per course)

**Reading (words per minute):**
| Purpose \ difficulty | No new concepts | Some new | Many new |
|---|---|---|---|
| Survey (skim main ideas) | 500 | 350 | 250 |
| Understand (each sentence) | 250 | 180 | 130 |
| Engage (problems, inferences, evaluating) | 130 | 90 | 65 |
Page densities: 450 words (paperback, 6×9 journal page), 600 (monograph), 750 (textbook page / two-column article). Default for a typical intro textbook: Understand, some new concepts → 180 wpm.

**Writing (per 250-word page, single draft):** reflection/narrative ≈ 45 min · argument/analysis ≈ 1.5 h · research ≈ 3 h; add 50–100% when drafting + revision are required.

**Video/audio:** runtime × 1.5 (pausing, notes, rewatching); × 2 for dense technical demos students must follow along.

**Other tasks (heuristics, state them):** discussion initial post 45–60 min + 15 min per reply (+ reading peers' posts 15–20 min) · quiz ≈ 1–1.5 min per item + 10 min review · auto-graded homework (MyLab/ALEKS) ≈ 3–5 min per problem · labs: author's estimate × 1.5 for first-time users · project milestones: author's estimate, then sanity-check with a peer.

## §3 Procedure

1. Inventory per module: Canvas page word counts (extractor computes them), linked readings (pages × density), video minutes (ask or read durations), activities and assessments by type.
2. Convert with §2; sum per week (map modules to weeks via the schedule).
3. Compare to target; flag overload, thin weeks, spikes; check the ⅓ / ⅔ balance.
4. Report a per-week table + one-line recommendation per flagged week (move to optional, split a milestone, shift a due date).

`scripts/workload.py` does the arithmetic from a JSON inventory; unknown durations are listed as "needs input" rather than guessed silently.

## Public sources

- Course Workload Estimator, with the reasoning behind each rate: https://cte.rice.edu/resources/workload-estimator · University of Ottawa copy: https://saea-tlss.uottawa.ca/en/teaching-technologies/teaching-toolbox/student-workload-estimator
- Credit hour definition, 34 CFR 600.2: https://www.ecfr.gov/current/title-34/section-600.2
- Video, discussion, quiz, homework, and lab rates are this skill's heuristics [H]. Say so in the report.
