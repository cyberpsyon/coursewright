/* canvas_sweep_browser.js - same bundle as canvas_sweep.py, built inside your signed-in
 * Canvas tab (session cookies, GET requests only), for when the sandbox cannot reach the
 * Canvas host. Run the whole file with your browser tool's JavaScript runner on any page of the course's
 * Canvas domain, then call:
 *
 *     __sweep.start(COURSE_ID, {templateModules: ["Student Resources"]})   // returns at once
 *     __sweep.status()        // poll every ~20 s: "running: pages 40/103" ... "done"
 *     __sweep.summary()       // counts, skipped types - safe to print
 *     __sweep.download()      // ONLY after the user OKs it: saves course_content_bundle_<id>.json
 *                             // to the Downloads folder; then stage it into the sandbox
 *
 * Why the start/poll split: one browser call times out at ~45 s and a 100-page course takes
 * longer, so the work runs as a background promise and you poll. Never print the bundle
 * itself through the tool (signed URLs and query strings trip the output filters, and it
 * is far too large); move it as a file.
 *
 * Read-only: fetch() GETs to /api/v1 and /api/quiz/v1 on the same origin. Throttling
 * (403 "Rate Limit Exceeded" or 429) is retried with backoff.
 */
(function () {
  const S = { state: "idle", note: "", bundle: null };
  const H = { headers: { Accept: "application/json" }, credentials: "same-origin" };
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  async function get(url, tries = 8) {
    for (let t = 0; t < tries; t++) {
      const r = await fetch(url, H);
      // Canvas leaky-bucket throttle: slow down before it bites, back off hard when it does.
      const left = parseFloat(r.headers.get("X-Rate-Limit-Remaining") || "700");
      if (left < 200) await sleep(1500);
      if (r.ok) return { json: await r.json(), link: r.headers.get("Link") || "" };
      if (r.status === 403 || r.status === 429) { await sleep(2000 * (t + 1)); continue; }
      throw new Error(`HTTP ${r.status} on ${url.split("?")[0]}`);
    }
    throw new Error(`throttled on ${url.split("?")[0]}`);
  }
  async function all(url) {
    let out = [], u = url;
    while (u) {
      const { json, link } = await get(u);
      if (!Array.isArray(json)) return json;
      out = out.concat(json);
      const m = link.match(/<([^>]+)>;\s*rel="next"/);
      u = m ? m[1] : null;
    }
    return out;
  }
  const tabVisible = (tabs, id) => {
    const t = (tabs || []).find((x) => x.id === id);
    return !!t && t.hidden !== true && (!t.visibility || ["public", "members"].includes(t.visibility));
  };

  async function run(cid, opts) {
    const api = `/api/v1/courses/${cid}`;
    const b = { course: null, pages: [], assignments: [], discussions: [], announcements: [],
      quizzes: [], new_quizzes: [], rubrics: [], titles: [], modules: [], tabs: [],
      tab_visibility: {}, unreachable_published: [], skipped: [], external_links: [],
      all_page_urls: [], transport: "browser" };
    const attempt = async (label, fn) => {
      S.note = label;
      try { return await fn(); } catch (e) { b.skipped.push({ what: label, why: String(e.message).slice(0, 200) }); return null; }
    };
    b.course = await attempt("course", async () => (await get(`${api}?include[]=syllabus_body`)).json);
    b.tabs = (await attempt("tabs", () => all(`${api}/tabs?per_page=100`))) || [];
    const tv = {};
    ["pages", "assignments", "discussions", "quizzes", "announcements", "syllabus", "modules"]
      .forEach((k) => (tv[k] = tabVisible(b.tabs, k)));
    b.tab_visibility = tv;
    b.modules = (await attempt("modules", () => all(`${api}/modules?include[]=items&per_page=100`))) || [];
    const modPages = new Set(), modIds = new Set();
    b.modules.filter((m) => m.published).forEach((m) => (m.items || []).filter((i) => i.published).forEach((i) => {
      if (i.type === "Page" && i.page_url) modPages.add(i.page_url);
      else if (i.content_id != null) modIds.add(String(i.content_id));
    }));
    const front = await attempt("front page", async () => (await get(`${api}/front_page`)).json);
    // One paginated request returns every page WITH its body - no per-page GETs to throttle.
    const plist = (await attempt("pages", () => all(`${api}/pages?per_page=100&include[]=body`))) || [];
    b.all_page_urls = plist.map((p) => p.url);
    for (const p of plist.filter((p) => p.published)) {
      let full = p;
      if (full.body == null) {  // older Canvas without include[]=body: fetch singly, paced
        S.note = `page ${p.title}`;
        full = await attempt(`page ${p.title}`, async () => (await get(`${api}/pages/${encodeURIComponent(p.url)}`)).json);
        await sleep(250);
        if (!full) continue;
      }
      const isFront = b.course && b.course.default_view === "wiki" && front && front.url === full.url;
      full.visible = !!((tv.modules && modPages.has(full.url)) || tv.pages || isFront);
      b.pages.push(full);
    }
    const mark = (arr, tab) => (arr || []).filter((x) => x.published).map((x) => {
      x.visible = !!((tv.modules && modIds.has(String(x.id))) || tv[tab]); return x; });
    b.assignments = mark(await attempt("assignments", () => all(`${api}/assignments?per_page=100`)), "assignments");
    b.discussions = mark(await attempt("discussions", () => all(`${api}/discussion_topics?per_page=100`)), "discussions");
    b.announcements = mark(await attempt("announcements", () => all(`${api}/discussion_topics?only_announcements=true&per_page=100`)), "announcements");
    b.quizzes = mark(await attempt("quizzes", () => all(`${api}/quizzes?per_page=100`)), "quizzes");
    for (const q of b.quizzes) {
      S.note = `questions: ${q.title}`;
      const qs = (await attempt(`questions ${q.title}`, () => all(`${api}/quizzes/${q.id}/questions?per_page=100`))) || [];
      q.questions = qs.map((x) => ({ position: x.position, question_name: x.question_name,
        question_text: x.question_text,
        correct_comments_html: x.correct_comments_html || x.correct_comments,
        incorrect_comments_html: x.incorrect_comments_html || x.incorrect_comments,
        neutral_comments_html: x.neutral_comments_html || x.neutral_comments,
        answers: (x.answers || []).map((a) => ({ text: a.html || a.text, comments: a.comments_html || a.comments })) }));
      await sleep(250);
    }
    for (const a of b.assignments.filter((a) => a.is_quiz_lti_assignment)) {
      const items = (await attempt(`new quiz ${a.name}`, () => all(`/api/quiz/v1/courses/${cid}/quizzes/${a.id}/items`))) || [];
      b.new_quizzes.push({ assignment_id: a.id, title: a.name, visible: a.visible,
        items: items.map((it) => JSON.stringify(it.entry || it).slice(0, 20000)) });
    }
    b.assignments.filter((a) => a.rubric).forEach((a) => b.rubrics.push({ assignment: a.name, visible: a.visible,
      criteria: a.rubric.map((c) => ({ description: c.description, long_description: c.long_description,
        ratings: (c.ratings || []).map((r) => ({ points: r.points, description: r.description, long_description: r.long_description })) })) }));
    b.modules.filter((m) => m.published).forEach((m) => {
      b.titles.push({ kind: "Module", text: m.name });
      (m.items || []).filter((i) => i.published).forEach((i) => b.titles.push({ kind: i.type, text: i.title, module: m.name }));
    });
    if (b.course && b.course.syllabus_body != null) b.syllabus_visible = !!tv.syllabus;
    // provenance
    const tm = new Set((opts.templateModules || []).map((s) => s.trim().toLowerCase()));
    const tPages = new Set(), tIds = new Set();
    b.modules.filter((m) => tm.has((m.name || "").trim().toLowerCase())).forEach((m) => (m.items || []).forEach((i) => {
      if (i.page_url) tPages.add(i.page_url); if (i.content_id != null) tIds.add(String(i.content_id)); }));
    b.pages.forEach((p) => (p.origin = tPages.has(p.url) ? "template" : "course"));
    ["assignments", "discussions", "quizzes"].forEach((k) => b[k].forEach((x) => (x.origin = tIds.has(String(x.id)) ? "template" : "course")));
    // external links (located, never fetched)
    const host = location.hostname, links = {};
    const collect = (html, where) => {
      const d = document.createElement("div"); d.innerHTML = html || "";
      d.querySelectorAll("a[href],img[src],iframe[src]").forEach((e) => {
        const u = (e.getAttribute("href") || e.getAttribute("src") || "").trim();
        if (!/^https?:\/\//i.test(u)) return;
        try { if (new URL(u).hostname === host) return; } catch (x) { return; }
        (links[u] = links[u] || new Set()).add(where);
      });
    };
    if (b.syllabus_visible) collect(b.course.syllabus_body, "Syllabus: Course Syllabus");
    b.pages.filter((p) => p.visible).forEach((p) => collect(p.body, `Page: ${p.title}`));
    b.assignments.filter((a) => a.visible).forEach((a) => collect(a.description, `Assignment: ${a.name}`));
    b.discussions.filter((a) => a.visible).forEach((a) => collect(a.message, `Discussion: ${a.title}`));
    b.announcements.filter((a) => a.visible).forEach((a) => collect(a.message, `Announcement: ${a.title}`));
    b.quizzes.filter((a) => a.visible).forEach((a) => collect(a.description, `Quiz: ${a.title}`));
    b.modules.filter((m) => m.published).forEach((m) => (m.items || []).filter((i) => i.published && i.external_url)
      .forEach((i) => (links[i.external_url] = links[i.external_url] || new Set()).add(`Module: ${m.name} > ${i.title}`)));
    b.external_links = Object.keys(links).sort().map((u) => ({ url: u, found_in: [...links[u]].sort() }));
    [["pages", "Page", "title"], ["assignments", "Assignment", "name"], ["discussions", "Discussion", "title"],
     ["quizzes", "Quiz", "title"], ["announcements", "Announcement", "title"]].forEach(([k, t, f]) =>
      b[k].filter((x) => !x.visible).forEach((x) => b.unreachable_published.push({ type: t, title: x[f] })));
    return b;
  }

  window.__sweep = {
    start(cid, opts = {}) {
      S.state = "running"; S.note = "starting"; S.bundle = null;
      run(cid, opts).then((b) => { S.bundle = b; S.state = "done"; S.note = ""; })
        .catch((e) => { S.state = "error"; S.note = String(e.message).slice(0, 200); });
      return "started";
    },
    status() { return S.state === "running" ? `running: ${S.note}` : `${S.state}${S.note ? ": " + S.note : ""}`; },
    summary() {
      const b = S.bundle; if (!b) return "no bundle yet";
      return `pages ${b.pages.length}, assignments ${b.assignments.length}, discussions ${b.discussions.length}, ` +
        `announcements ${b.announcements.length}, quizzes ${b.quizzes.length} (questions ${b.quizzes.reduce((n, q) => n + (q.questions || []).length, 0)}), ` +
        `new quizzes ${b.new_quizzes.length}, rubrics ${b.rubrics.length}, titles ${b.titles.length}, ` +
        `unreachable ${b.unreachable_published.length}, external links ${b.external_links.length}, ` +
        `skipped: ${b.skipped.map((s) => s.what).join("; ") || "none"}`;
    },
    download() {
      const b = S.bundle; if (!b) return "no bundle yet";
      const id = (b.course && b.course.id) || "course";
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([JSON.stringify(b)], { type: "application/json" }));
      a.download = `course_content_bundle_${id}.json`;
      document.body.appendChild(a); a.click(); a.remove();
      return `saved ${a.download} (${Math.round(JSON.stringify(b).length / 1024)} KB) to the browser's download folder`;
    },
  };
  return "loaded __sweep";
})();
