# Accessibility and UDL

## §1 Standard (decision D10)

- **Legal floor: WCAG 2.1 Level AA.** The DOJ ADA Title II rule (published Apr 24, 2024) adopts WCAG 2.1 AA for state and local government web content and mobile apps, including public colleges and their LMS course content. The Apr 20, 2026 interim final rule moved compliance dates to **Apr 26, 2027** (total population ≥ 50,000) and **Apr 26, 2028** (smaller entities and special district governments). The underlying obligation to provide accessible programs never paused. HHS's Section 504 rule has its own WCAG 2.1 AA timeline for recipients of HHS funds. Re-check dates with a quick search before quoting them in a report; this area changes.
- **Design target: WCAG 2.2 AA** (current W3C recommendation, Oct 2023). Extra 2.2 criteria to check: 2.4.11 Focus Not Obscured (Minimum), 2.5.7 Dragging Movements, 2.5.8 Target Size (Minimum, 24×24 px), 3.2.6 Consistent Help, 3.3.7 Redundant Entry, 3.3.8 Accessible Authentication (Minimum). (4.1.1 Parsing is obsolete in 2.2.)
- Report 2.1 AA failures as **legal-risk** items; 2.2-only items as **best practice**. Never claim conformance from automated checks alone.

- **Reviewing and fixing are different jobs.** This file supports a design review: sample, score, and report patterns. When the person needs to *fix* a course, hand off to `canvas-accessibility` if it's installed. It opens the Word, PowerPoint, PDF and Excel files inside an export, checks quiz questions, writes corrected HTML, and plans the work back from the deadline. Without it, do the fixes by hand from §2 to §5.
- **Files in an active course count.** The rule's exception for older documents doesn't cover files people currently use to take part in a class. Don't tell anyone an old PDF is exempt.

## §2 What the scanners check automatically (`scripts/course_checks.py` and the in-page analyzer in `scripts/canvas_extract.js` use the same rule IDs)

| Rule | What's flagged | WCAG | Check |
|---|---|---|---|
| A01 img-alt-missing | `<img>` with no `alt` attribute | 1.1.1 | CA-8.4 |
| A02 img-alt-suspect | alt looks like a filename, "image", "picture", "graphic", >150 chars, or duplicates nearby text | 1.1.1 | CA-8.4 |
| A03 heading-skip | heading levels jump (h2 → h4) or a page starts below h2 (Canvas page title is h1) | 1.3.1 | CA-8.3 |
| A04 heading-empty | heading with no text | 1.3.1 / 2.4.6 | CA-8.3 |
| A05 fake-heading | bold/large paragraph used as a heading (whole `<p>` is `<strong>`/`<b>` and short) | 1.3.1 | CA-8.3 |
| A06 link-text-vague | link text "click here", "here", "link", "read more", "more", bare URL | 2.4.4 | CA-8.3 |
| A07 link-same-text-diff-dest | same link text pointing to different URLs on one page | 2.4.4 | CA-8.3 |
| A08 table-no-header | data table with no `<th>` | 1.3.1 | CA-8.3 |
| A09 table-no-caption | data table with no `<caption>` (best practice) | 1.3.1 | CA-8.3 |
| A10 table-layout | table used for layout (single row/col, nested tables, `role=presentation` missing) | 1.3.1 | CA-8.3 |
| A11 contrast-inline | inline `color` / `background-color` pairs under 4.5:1 (3:1 for ≥ 18.66px bold / 24px) | 1.4.3 | CA-8.2 |
| A12 color-only | text styled by color alone with words like "in red", "highlighted in", "green items" | 1.4.1 | CA-8.2 |
| A13 underline-non-link | `<u>` or `text-decoration: underline` on non-links | — (usability) | CA-8.1 |
| A14 iframe-title | `<iframe>` without a `title` | 4.1.2 | CA-8.6 |
| A15 media-captions-unknown | embedded video/audio (YouTube, Vimeo, Kaltura, Studio, `<video>`) – caption status can't be confirmed automatically → manual check | 1.2.2 | CA-8.5 |
| A16 file-link-document | links to .pdf/.docx/.pptx/.xlsx → document accessibility must be checked (tags, headings, reading order, alt text). `canvas-accessibility` opens these files | 1.3.1 etc. | CA-8.3 |
| A17 long-text-block | > 300 words without a heading, or paragraph > 150 words | — (CLT/readability) | CA-8.2 |
| A18 font-size-small | inline font-size < 12px / < 0.75em | 1.4.4 | CA-8.2 |
| A19 blink-marquee | `<blink>`, `<marquee>`, animated GIF without control | 2.2.2 / 2.3.1 | CA-8.6 |
| A20 lang-change | long passage in another language without `lang` (heuristic) | 3.1.2 | CA-8.3 |
| A21 empty-link | link with no text and no accessible name | 2.4.4 / 4.1.2 | CA-8.3 |
| A22 list-fake | lines starting with "-", "•", "1." inside `<p>`/`<br>` instead of list markup | 1.3.1 | CA-8.3 |

## §3 Manual checks (automation can't do these)

Alt text *quality* in context (function, not just appearance; assessment images don't give the answer away) · caption accuracy (auto-captions edited) and transcripts for audio · audio description or descriptive narration when visuals carry meaning · keyboard-only walk-through of interactive content (H5P, DesignPLUS tools, embedded apps) · focus visible and not obscured · reading order of PDFs and slides · math accessibility (MathML/LaTeX via Canvas equation editor, not images of equations) · color meaning in charts · timed activities and the accommodation process · third-party tool accessibility statements (VPAT/ACR links, CA-8.7) · mobile view (Canvas Student app) · plain language and defined jargon.

## §4 Institution tools

Use the tools in the active institution profile, in its order. If it lists none: start with the LMS's built-in checker on the pages students use most, then UDOIT or Ally if licensed, WAVE or axe in the browser, PAC or Acrobat for PDFs, and the Word and PowerPoint checkers. Finish with a keyboard-only pass. Every tool flags some false positives.

## §5 Documents and media

- Prefer Canvas pages (HTML) over PDFs for reading content (OSCQR 34).
- Word/PowerPoint: built-in heading styles, alt text, real lists and tables, unique slide titles, reading order, Accessibility Checker clean.
- PDFs: tagged, real text (no scans without OCR), title and language set, headings and reading order.
- Video: accurate captions; transcripts for audio-only; player with keyboard controls; no autoplay; segment long lectures.
- Math/STEM: equation editor; describe graphs; provide data tables for charts.

## §6 UDL 3.0 considerations to check (CA-9.8)

| Principle | Look for (concrete Canvas evidence) |
|---|---|
| Engagement (why) | Relevance stated per module; choice of topic/context where the skill allows; belonging signals; predictable routines; self-assessment and reflection; options for collaboration |
| Representation (what) | Captions/transcripts; text + visual; glossary/vocabulary support; background knowledge activated; examples reflecting diverse identities; downloadable/print options |
| Action & expression (how) | More than one way to show mastery **with the same criteria** where the format isn't the target skill; scaffolds (templates, checklists, exemplars); tools for planning and progress monitoring; assistive-tech-compatible tools |

UDL removes barriers without lowering expectations: same objective, same criteria, more paths.

## Public sources

- DOJ Title II compliance dates: https://www.federalregister.gov/documents/2026/04/20/2026-07663/extension-of-compliance-dates-for-nondiscrimination-on-the-basis-of-disability-accessibility-of-web
- DOJ and HHS deadlines for colleges, EDUCAUSE Review: https://er.educause.edu/articles/2026/6/doj-and-hhs-extend-web-accessibility-deadlines-to-2027-2028
- UDL Guidelines 3.0: https://udlguidelines.cast.org/
- OSCQR (CC BY 4.0, SUNY Online): https://oscqr.suny.edu/
