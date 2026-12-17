/* canvas_live.js - read a course's live pages for the accessibility scan, and write approved fixes back.
 * Runs inside your own signed-in Canvas tab, so it needs no token. Load the whole file, then:
 *
 *   __a11y.pull(COURSE_ID)      starts reading and returns at once (one browser call times out near 45 s)
 *   __a11y.status()             poll every 20 s or so until it says "done"
 *   __a11y.save()               after the person says yes: asks the browser to save canvas_live_<id>.json
 *
 *   __a11y.check(COURSE_ID, FIXES)   dry run. Compares each live page with the version that was scanned
 *   __a11y.apply(COURSE_ID, FIXES)   after the person approves the batch: backs up, writes, reads back
 *   __a11y.backup()                  saves the original HTML of everything that was changed
 *
 * FIXES is [{key, title, original, html}] from fixes.json. Pages, the syllabus, assignments, discussions and
 * classic quiz instructions can be written. Quiz questions can't: change those by hand.
 * It never sends a publish setting, never deletes, and skips any page that changed after the scan.
 */
(function () {
  const S = { state: "idle", note: "", data: null, old: {} };
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function call(url, opt = {}, tries = 7) {
    for (let t = 0; t < tries; t++) {
      const r = await fetch(url, { credentials: "same-origin", ...opt, headers: { Accept: "application/json", ...(opt.headers || {}) } });
      if (parseFloat(r.headers.get("X-Rate-Limit-Remaining") || "700") < 200) await sleep(1200);
      if (r.ok) return { json: await r.json(), link: r.headers.get("Link") || "" };
      const body = await r.text().catch(() => "");
      if (r.status === 429 || (r.status === 403 && /rate limit/i.test(body))) { await sleep(1500 * (t + 1)); continue; }
      throw new Error(`HTTP ${r.status} on ${url.split("?")[0]}`);
    }
    throw new Error(`Canvas kept asking to slow down on ${url.split("?")[0]}`);
  }
  async function all(url) {
    let out = [];
    while (url) {
      const { json, link } = await call(url);
      if (!Array.isArray(json)) return json;
      out = out.concat(json);
      const m = link.match(/<([^>]+)>;\s*rel="next"/); url = m ? m[1] : null;
    }
    return out;
  }
  async function read(cid) {
    const api = `/api/v1/courses/${cid}`, d = { course: null, skipped: [], file_names: {}, new_quizzes: [] };
    const get = async (what, fn, empty = []) => { S.note = what; try { return await fn(); } catch (e) { d.skipped.push({ what, why: String(e.message).slice(0, 160) }); return empty; } };
    const c = await get("course", async () => (await call(`${api}?include[]=syllabus_body`)).json, null);
    d.course = c && { id: c.id, name: c.name, course_code: c.course_code, syllabus_body: c.syllabus_body };
    const tabs = await get("navigation", () => all(`${api}/tabs?per_page=100`));
    const shown = (id) => tabs.some((t) => t.id === id && !t.hidden && (!t.visibility || ["public", "members"].includes(t.visibility)));
    const mods = await get("modules", () => all(`${api}/modules?include[]=items&per_page=100`));
    const inPage = new Set(), inId = new Set();
    mods.filter((m) => m.published).forEach((m) => (m.items || []).filter((i) => i.published).forEach((i) => i.page_url ? inPage.add(i.page_url) : i.content_id != null && inId.add(`${i.type}:${i.content_id}`)));
    const modTab = shown("modules"), live = (L) => L.filter((x) => x.published !== false);
    const keep = (L, type, tab, f) => live(L).map((x) => ({ ...f(x), id: x.id, visible: (modTab && inId.has(`${type}:${x.id}`)) || shown(tab) }));
    const pages = live(await get("pages", () => all(`${api}/pages?per_page=100&include[]=body`)));
    d.pages = [];
    for (const p of pages) {
      const b = p.body != null ? p : await get(`page ${p.title}`, async () => (await call(`${api}/pages/${encodeURIComponent(p.url)}`)).json, null);
      if (b) d.pages.push({ url: b.url, title: b.title, body: b.body || "", front_page: !!b.front_page, visible: (modTab && inPage.has(b.url)) || shown("pages") || !!b.front_page });
    }
    const asg = await get("assignments", () => all(`${api}/assignments?per_page=100`));
    d.assignments = keep(asg, "Assignment", "assignments", (a) => ({ name: a.name, description: a.description, quiz_id: a.quiz_id, discussion_topic: a.discussion_topic ? true : undefined }));
    d.discussions = keep(await get("discussions", () => all(`${api}/discussion_topics?per_page=100`)), "Discussion", "discussions", (x) => ({ title: x.title, message: x.message }));
    d.quizzes = keep(await get("quizzes", () => all(`${api}/quizzes?per_page=100`)), "Quiz", "quizzes", (x) => ({ title: x.title, description: x.description }));
    for (const q of d.quizzes) q.questions = (await get(`questions in ${q.title}`, () => all(`${api}/quizzes/${q.id}/questions?per_page=100`))).map((x) => ({ question_text: x.question_text, answers: (x.answers || []).map((a) => ({ text: a.html || "" })) }));
    for (const a of live(asg).filter((x) => x.is_quiz_lti_assignment)) d.new_quizzes.push({ assignment_id: a.id, title: a.name, visible: shown("assignments") || inId.has(`Assignment:${a.id}`), items: (await get(`questions in ${a.name}`, () => all(`/api/quiz/v1/courses/${cid}/quizzes/${a.id}/items?per_page=100`))).map((i) => i.entry || i) });
    (await get("file names", () => all(`${api}/files?per_page=100`))).forEach((f) => (d.file_names[f.id] = f.display_name));
    return d;
  }

  const same = (a, b) => { const n = (h) => { const e = document.createElement("div"); e.innerHTML = h || ""; return e.innerHTML.replace(/\s+/g, " ").trim(); }; return n(a) === n(b); };
  function where(cid, key) {
    const api = `/api/v1/courses/${cid}`, i = key.indexOf(":"), kind = i < 0 ? key : key.slice(0, i), id = encodeURIComponent(key.slice(i + 1));
    return { syllabus: { get: `${api}?include[]=syllabus_body`, put: api, read: (j) => j.syllabus_body, body: (h) => ({ course: { syllabus_body: h } }) },
      page: { get: `${api}/pages/${id}`, read: (j) => j.body, body: (h) => ({ wiki_page: { body: h } }) },
      assignment: { get: `${api}/assignments/${id}`, read: (j) => j.description, body: (h) => ({ assignment: { description: h } }) },
      discussion: { get: `${api}/discussion_topics/${id}`, read: (j) => j.message, body: (h) => ({ message: h }) },
      quiz: { get: `${api}/quizzes/${id}`, read: (j) => j.description, body: (h) => ({ quiz: { description: h, notify_of_update: false } }) } }[kind];
  }
  const token = () => decodeURIComponent((document.cookie.match(/(?:^|;\s*)_csrf_token=([^;]+)/) || [])[1] || "");
  async function run(cid, fixes, write) {
    const out = [];
    for (const f of fixes) {
      const w = where(cid, f.key), done = (result) => out.push({ key: f.key, title: f.title, result });
      if (!w) { done("by hand: this type can't be written here"); continue; }
      if (!f.html || /(\$|%24)(IMS[-_]CC|WIKI_REF|CANVAS_)/.test(f.html)) { done("skipped: export-only links or no fix"); continue; }
      try {
        const now = (await call(w.get)).json;
        if (!same(w.read(now), f.original)) { done("skipped: changed since the scan"); continue; }
        if (!write) { done("ready"); continue; }
        S.old[f.key] = { title: f.title, html: w.read(now) };
        try { localStorage.setItem(`a11y-backup-${cid}-${f.key}`, JSON.stringify({ at: new Date().toISOString(), html: w.read(now) })); } catch (e) { /* storage is full or blocked: S.old still has it */ }
        await call(w.put || w.get, { method: "PUT", headers: { "Content-Type": "application/json", "X-CSRF-Token": token() }, body: JSON.stringify(w.body(f.html)) }, 3);
        const after = (await call(w.get)).json;
        if (now.published !== after.published) done("CHECK: publish state changed");
        else done(same(w.read(after), f.html) ? "saved" : "saved, but Canvas adjusted the HTML. Look at the page");
      } catch (e) { done(`failed: ${String(e.message).slice(0, 120)}`); }
      await sleep(200);
    }
    return out;
  }
  function file(name, obj) { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify(obj)], { type: "application/json" })); a.download = name; document.body.appendChild(a); a.click(); a.remove(); return `asked the browser to save ${name}. If a Save window is open, the person has to finish it. Check that the file is there before you go on`; }
  window.__a11y = {
    pull(cid) { S.state = "running"; S.data = null; read(cid).then((d) => { S.data = d; S.state = "done"; S.note = `${d.pages.length} pages, ${d.assignments.length} assignments, ${d.discussions.length} discussions, ${d.quizzes.length + d.new_quizzes.length} quizzes. Skipped: ${d.skipped.map((s) => s.what).join("; ") || "nothing"}`; }).catch((e) => { S.state = "error"; S.note = String(e.message).slice(0, 160); }); return "started"; },
    status() { return `${S.state}: ${S.note}`; },
    data() { return S.data; },
    save() { return S.data ? file(`canvas_live_${(S.data.course || {}).id || "course"}.json`, S.data) : "nothing to save yet"; },
    check(cid, fixes) { return run(cid, fixes, false); },
    apply(cid, fixes) { return run(cid, fixes, true); },
    backup() { return Object.keys(S.old).length ? file("a11y_backup.json", S.old) : "nothing was changed in this tab"; },
  };
  return "loaded __a11y";
})();
