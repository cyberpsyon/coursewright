# Assess Report: Findings Schema, Verification, Delivery

## §1 findings.json (authored by the reviewer; rendered by `scripts/build_report.py`)

```json
{
  "course": { "name": "Introduction to Computing", "code": "CIS-101-001" },
  "review": { "mode": "full|essentials|quick", "profile": "generic", "modality": "online async", "source": "canvas-api|imscc|documents|web", "date": "2026-12-11" },
  "strengths": ["Every module follows the same Overview → Content → Activity → Assessment → Wrap-Up path."],
  "rsi_summary": "Response time (24–48 h) and feedback turnaround stated; weekly announcements planned; no plan for monitoring inactive students.",
  "checks": [
    {
      "id": "CA-5.3", "title": "Instructor interaction plan stated", "status": "not_met",
      "note": "Response time appears in the syllabus, but no feedback turnaround or announcement cadence anywhere.",
      "evidence": [ { "where": "syllabus", "quote": "I usually respond within 24-48 hours" },
                    { "where": "searched: syllabus, page:course-overview-start-here, page:meet-your-instructor", "quote": "" } ],
      "fix": "Add a 'How I'll interact with you' section to Start Here (feedback turnaround in days, plus one weekly announcement).",
      "fix_size": "minor",
      "fix_html": "<h2>How I'll interact with you</h2>…",
      "verified": true
    }
  ],
  "beyond": [ { "id": "CA-9.2", "title": "Retrieval and spacing", "rating": "opportunity", "note": "…", "evidence": [], "recommendation": "…" } ],
  "workload": { "...": "output of scripts/workload.py --json" },
  "readiness": { "title": "Launch checklist", "rows": [ { "id": "R1", "deliverable": "Home page", "status": "met", "note": "…" } ] },
  "research_notes": ["CLT note: this review treats cognitive load as intrinsic + extraneous (Sweller et al. 2019); the course's reading teaches three types."],
  "limitations": ["Video captions not verified (no media access).", "Publisher platform (MyLab) content not reviewed."]
}
```

- `status`: `met` · `not_met` · `na` (give the reason in `note`) · `cant_verify` (say what evidence was missing).
- Every `not_met` has `evidence`, `fix`, `fix_size` (`minor` ≤ ½ h · `moderate` ½–2 h · `major` 2+ h). Add `fix_html` when a paste-ready snippet exists (use `page-patterns.md`).
- `readiness` is optional. Use it only when the active institution profile has a readiness checklist (§3 of the profile).
- `review.profile` is the name of the active institution profile.
- Score all 44 QM-mapped checks (CA-1.1 … CA-8.7) in a full review. OSCQR-only checks (CA-1.10, 1.11, 3.7, 5.5, 5.6, 6.5, 9.12) and beyond-rubric checks (CA-9.x) as available.
- Evidence quotes: short (≤ 25 words), exact, from student-facing text. Never paste text from a licensed rubric.

## §2 Verification (decided: evidence + independent check)

1. **Self-check while drafting:** each `not_met` cites location + quote, or a list of where you searched for something missing.
2. **Independent check on full reviews:** spawn one fresh agent (Agent tool, general-purpose) that has **not** seen your reasoning. Give it: the check definitions for every `not_met` and `cant_verify` (copy rows from `standards-crosswalk.md`), the evidence text you saved (`review/digest.txt`, `review/course-text-*.txt`, `review/auto-findings.json`), and the instruction: *"For each listed check, decide Met / Not Met / Can't verify from the evidence only. Look hard for evidence that the standard IS met (another page, the syllabus, a template page) before agreeing it's Not Met. Return JSON: id, verdict, evidence, one-line reason."* Where it disagrees, re-examine and either revise (`verified: false` + note) or keep with a stronger citation (`verified: true`). Tell the user how many findings changed. If no agent tool is available, do a second pass yourself: start from the evidence files, try to prove each Not Met wrong, and say in the report that the check wasn't independent.
3. Quick checks and essentials scans: step 1 only.

Save evidence to the workspace before step 2 (`review/` folder): the digest, the full text in chunks, and the auto findings. Without saved evidence the verifier can't work.

## §3 Delivery

- Build: `python3 -I scripts/build_report.py review/findings.json --auto review/auto-findings.json --out review/<course-code>-review.html`.
- Open/inspect the HTML once (headless check or read back key sections). Fix rendering issues.
- Publish it as a private artifact when the Artifact tool is available (it's a page the user will come back to and may share with faculty); otherwise send the file. Reply with: QM-aligned estimate, Essentials met, the top 3–5 fixes, and what couldn't be checked. Don't restate the whole report.
- Offer next step: Revise mode (draft the fixes, then apply after approval in a sandbox/unpublished shell).

## §4 Tone

Findings are about the course, not the person. Lead with real strengths. Phrase fixes as actions ("Add…", "Move…", "Replace…"). When the course is an SME's, write fixes so the user can forward them as they are.
