// Runs canvas_live.js against a pretend Canvas. No network, no real course.  node tests/test_canvas_live.mjs
import fs from "node:fs";
import assert from "node:assert";
const src = fs.readFileSync(new URL("../course-design/skills/canvas-accessibility/scripts/canvas_live.js", import.meta.url), "utf8");
const db = { pages: { welcome: { url: "welcome", title: "Welcome", body: '<p><img src="/courses/1/files/9/preview"></p>', published: true, front_page: true }, edited: { url: "edited", title: "Edited", body: "<p>newer words</p>", published: true } }, writes: [], limited: 1 };
const reply = (json, status = 200, link = "") => ({ ok: status < 400, status, headers: { get: (h) => (h === "Link" ? link : null) }, json: async () => json, text: async () => (status === 403 ? "Rate Limit Exceeded" : "") });
globalThis.window = globalThis;
globalThis.document = { cookie: "_csrf_token=abc%3D", createElement: () => ({ _h: "", set innerHTML(v) { this._h = v; }, get innerHTML() { return this._h; } }) };
globalThis.fetch = async (url, o = {}) => {
  const path = url.split("?")[0].replace("/api/v1/courses/1", "");
  if (o.method === "PUT") { const b = JSON.parse(o.body); assert.equal(o.headers["X-CSRF-Token"], "abc="); assert(!JSON.stringify(b).includes("published")); db.writes.push(path); if (path.startsWith("/pages/")) db.pages[path.slice(7)].body = b.wiki_page.body; return reply({}); }
  if (path === "/tabs" && db.limited-- > 0) return reply({}, 403);
  if (path === "") return reply({ id: 1, name: "Sample", syllabus_body: "<p>Syllabus</p>" });
  if (path === "/tabs") return reply([{ id: "modules" }]);
  if (path === "/modules") return reply([{ published: true, items: [{ published: true, page_url: "edited", type: "Page" }] }]);
  if (path === "/pages") return url.includes("page=2") ? reply([db.pages.edited]) : reply([db.pages.welcome, { url: "draft", title: "Draft", published: false }], 200, '</api/v1/courses/1/pages?page=2>; rel="next"');
  if (path.startsWith("/pages/")) return reply({ ...db.pages[path.slice(7)] });
  if (path === "/files") return reply([{ id: 9, display_name: "banner.png" }]);
  if (path === "/quizzes") return reply({}, 404);
  return reply([]);
};
(0, eval)(src);
__a11y.pull(1);
while (__a11y.status().startsWith("running")) await new Promise((r) => setTimeout(r, 50));
const d = __a11y.data();
assert.deepEqual(d.pages.map((p) => [p.url, p.visible]), [["welcome", true], ["edited", true]]);
assert.equal(d.file_names[9], "banner.png"); assert.equal(d.skipped[0].what, "quizzes");
const good = '<p><img src="/courses/1/files/9/preview" alt="Campus creek"></p>';
const fixes = [{ key: "page:welcome", title: "Welcome", original: db.pages.welcome.body, html: good }, { key: "page:edited", title: "Edited", original: "<p>old words</p>", html: "<p>x</p>" },
  { key: "question:1:1", title: "Q", original: "", html: "<p>x</p>" }, { key: "page:welcome", title: "W", original: "", html: '<img src="$IMS-CC-FILEBASE$/a.png">' }];
const r1 = (await __a11y.check(1, fixes)).map((x) => x.result.split(":")[0]);
assert.deepEqual(r1, ["ready", "skipped", "by hand", "skipped"]); assert.equal(db.writes.length, 0);
const r2 = (await __a11y.apply(1, fixes)).map((x) => x.result.split(":")[0]);
assert.deepEqual(r2, ["saved", "skipped", "by hand", "skipped"]); assert.deepEqual(db.writes, ["/pages/welcome"]); assert.equal(db.pages.welcome.body, good);
fs.writeFileSync(process.argv[2] || "/dev/null", JSON.stringify(d));
console.log("Live pull, dry run, write, and skip-if-changed all behave (pretend Canvas only)");
