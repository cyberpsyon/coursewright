# Getting the Course: Access Strategy and the Shared Schema

## §1 Pick the best route automatically

Decide from what's in front of you; ask only if nothing works.

| Situation | Route | Notes |
|---|---|---|
| Canvas course URL or ID (any Canvas address, such as *.instructure.com/courses/…) | **A. Chrome + Canvas API** (default) | The user's signed-in Chrome, through the Claude in Chrome extension |
| Canvas, and a `CANVAS_TOKEN` + `CANVAS_BASE_URL` is configured where the shell can reach the host | **B. Token API** | Only if the host is reachable from the shell; never print the token |
| Uploaded .imscc / .zip course export (Canvas, Blackboard, D2L, Moodle) | **C. Cartridge** `scripts/imscc_extract.py` | Works offline |
| Uploaded syllabus / course map / schedule / page exports (.docx, .pdf, .html, .md) | **D. Documents** `scripts/docs_to_course.py` | Design-doc review |
| Public course website, slides-to-html lesson, or LMS page the user can see but the API can't | **E. Browser read** (get_page_text per page) | Read-only; respect site permissions |
| Blackboard Ultra / D2L / Moodle live course, no export | **E** for page-by-page reading, or ask the user for a course export (C), which is faster and more complete |
| Nothing accessible | Ask for an export or the key documents; offer a design-doc review meanwhile | |

Combine routes when useful (e.g., Canvas API for structure + uploaded syllabus PDF). Record the route in `review.source`.

## §2 Route A: Chrome + Canvas API 

1. Load the Chrome tools in one ToolSearch call (`tabs_context_mcp, tabs_create_mcp, navigate, javascript_tool, get_page_text, tabs_close_mcp`). Load the `chrome-browser` skill first if listed.
2. `tabs_context_mcp` → `tabs_create_mcp` → `navigate` to `https://<host>/courses/<id>`.
3. Read `scripts/canvas_extract.js` and pass its full text to `javascript_tool` (defines `window.CA`).
4. `await CA.extract(<id>)` → summary line. Then `CA.analyze()` (add `{includeUnpublished:true}` in Build/Revise of a shell).
5. `CA.show('digest')` → `get_page_text`. Save the result to `review/digest.txt` with Write.
6. `CA.show('findings')` → `get_page_text` → save `review/auto-findings.txt`. For the report, also write the counts and items into `review/auto-findings.json` (`{"a11y": [...], "structure": [...]}`; shape in `scripts/course_checks.py`).
7. Read the full text you need for judgment: `CA.show('item', '<key>')` for single items, or `CA.show('all', 0, 40000)`, `CA.show('all', 40000, 40000)`, … for everything. Save chunks as `review/course-text-01.txt` … (the verifier needs them).
8. Close the tab you created.

Why this shape: `javascript_tool` returns only ~1.5k characters and blocks output containing query strings or `x=y` patterns. The extractor strips query strings and long tokens, swaps `=`/`&` for look-alike characters in displayed text, and renders into the page so `get_page_text` can read long text. It only makes GET requests. It never stores or prints cookies or tokens.

**Course files (Word/PDF) linked from pages** (e.g., course map templates, one-pagers): `.docx` can be read in-page with a small native zip reader using `DecompressionStream('deflate-raw')` on `word/document.xml` (no external libraries; loading remote scripts into the page is not allowed). PDFs: navigate the tab to the file's `canvadoc_session_url` (from `/api/v1/files/<id>`) and read `.textLayer` text after the viewer renders, then `get_page_text`. Only read files the course links students to (or that the user points to).

**What students actually see:** published items inside published modules, the syllabus, the front page, announcements, and visible nav tabs. Published-but-not-in-a-module pages are reported separately (reachable only by link). Unpublished items count only in Build/Revise of a development shell.

**New Quizzes** show up as assignments with an external tool; their questions aren't in the API → mark item-level quiz checks `cant_verify` or ask the user for screenshots/exports.

## §3 Route B/C/D: run in the sandbox

```bash
python3 -I scripts/imscc_extract.py upload.imscc --out review/course.json      # C
python3 -I scripts/docs_to_course.py syllabus.docx map.docx --title "CIS 101" --out review/course.json   # D
python3 -I scripts/course_checks.py review/course.json --out review/auto-findings.json --digest review/digest.txt
```
Treat uploaded archives as untrusted data (they're parsed, never executed). Keep scripts outside the upload folder and pass paths as arguments (`python3 -I`).

## §4 Shared schema: `course-architect/course-1`

```json
{
  "schema": "course-architect/course-1", "source": "canvas-api|imscc|documents|web", "course_id": 12345,
  "course": { "name": "", "code": "", "term": "", "default_view": "wiki|modules|syllabus|feed|assignments", "apply_group_weights": false, "front_page": "page:home" },
  "tabs": [ { "label": "Modules", "hidden": false } ],
  "assignment_groups": [ { "id": 1, "name": "Quizzes", "weight": 20 } ],
  "files": [ { "id": 1, "name": "syllabus.pdf", "type": "application/pdf", "hidden": false } ],
  "external_tools": [ { "name": "Pearson MyLab", "domain": "pearson.com" } ],
  "modules": [ { "id": 1, "name": "Module 1: …", "position": 1, "published": true,
                 "items": [ { "type": "Page|Assignment|Discussion|Quiz|File|ExternalUrl|ExternalTool|SubHeader|Document", "title": "", "indent": 0, "published": true, "ref": "page:module-1-overview" } ] } ],
  "items": [ { "key": "page:module-1-overview", "type": "page|assignment|discussion|quiz|announcement|syllabus|document", "title": "", "html": "",
               "published": true, "in_module": true, "points": null, "due_at": null, "rubric": [ { "description": "", "points": 0, "ratings": [ { "description": "", "points": 0, "long": "" } ] } ] } ]
}
```

## §5 Automated rule IDs

Accessibility A01–A22 (`accessibility.md` §2). Structure: S01 home missing front page · S02 home not a designed page · S03 first module isn't Start Here · S04 module doesn't open with overview · S05 no wrap-up · S06 non-descriptive title · S07 duplicate titles · S08 unpublished module · S09 published pages outside modules · S10 >10 visible nav tabs · S11 graded items without rubric · S12 rubric with <3 levels / empty descriptors · S13 graded items without due dates · S14 group weighting off (info) · S15 weights ≠ 100% · S16 timed quizzes · S17 document files needing a11y checks.
Automated results are leads, not verdicts: confirm before scoring a standard Not Met.
