/* course-architect: Canvas extractor + in-page analyzer.
 *
 * Run inside a logged-in Chrome tab on the Canvas host (any page of the course), via the
 * Claude in Chrome javascript_tool. Paste this whole file once; it defines window.CA.
 *
 *   await CA.extract(12345)        -> short summary; data kept in window.CA.data
 *   CA.analyze()                     -> short summary; findings kept in window.CA.findings
 *   CA.show('digest')                -> renders the digest into the page; then call get_page_text
 *   CA.show('findings')              -> a11y/structure findings as text
 *   CA.show('item', 'page:module-2-overview')   -> full text of one item (keys are in the digest)
 *   CA.show('all', 0, 40000)         -> all student-facing text, in 40k-char windows
 *   CA.show('json', 0, 40000)        -> normalized JSON (for saving into the workspace)
 *   CA.download()                    -> saves normalized JSON as a file (ask the user first: it is a download)
 *
 * Why render into the page: javascript_tool returns only ~1.5k chars and blocks output that
 * contains query strings. get_page_text reads long text. All URLs are stripped of ?query/#hash
 * and long tokens before display. Data stays in the page; nothing is sent anywhere else.
 * Read-only: only GET requests are made.
 */
(() => {
  const CA = (window.CA = window.CA || {});
  CA.version = '1.0.0';

  const clean = (s) =>
    String(s == null ? '' : s)
      .replace(/(https?:\/\/[^\s"'<>?#]+)[?#][^\s"'<>]*/g, '$1')
      .replace(/(?=[A-Za-z0-9_\-]*\d)(?=[A-Za-z0-9_\-]*[A-Z])[A-Za-z0-9_\-]{32,}/g, '[tok]')
      .replace(/verifier=\S+/g, '');

  async function getAll(path) {
    let url = path.includes('?') ? path + '&per_page=100' : path + '?per_page=100';
    let out = [];
    let guard = 0;
    while (url && guard++ < 50) {
      const r = await fetch(url, { headers: { Accept: 'application/json' }, credentials: 'same-origin' });
      if (!r.ok) return { error: r.status, path };
      const j = await r.json();
      out = out.concat(Array.isArray(j) ? j : [j]);
      const link = r.headers.get('Link') || '';
      const m = link.match(/<([^>]+)>;\s*rel="next"/);
      url = m ? m[1] : null;
    }
    return out;
  }
  async function getOne(path) {
    const r = await fetch(path, { headers: { Accept: 'application/json' }, credentials: 'same-origin' });
    if (!r.ok) return { error: r.status, path };
    return r.json();
  }

  // ---------- HTML analysis ----------
  const VAGUE = /^(click here|here|link|this link|read more|more|learn more|go|this|page|website|download|click)$/i;
  const NAMED = { black: '#000000', white: '#ffffff', red: '#ff0000', green: '#008000', blue: '#0000ff', yellow: '#ffff00', gray: '#808080', grey: '#808080', orange: '#ffa500', purple: '#800080', navy: '#000080', maroon: '#800000', teal: '#008080', silver: '#c0c0c0', lime: '#00ff00', aqua: '#00ffff', fuchsia: '#ff00ff', olive: '#808000' };
  function parseColor(c) {
    if (!c) return null;
    c = c.trim().toLowerCase();
    if (NAMED[c]) c = NAMED[c];
    let m = c.match(/^#([0-9a-f]{3})$/);
    if (m) return m[1].split('').map((x) => parseInt(x + x, 16));
    m = c.match(/^#([0-9a-f]{6})$/);
    if (m) return [0, 2, 4].map((i) => parseInt(m[1].substr(i, 2), 16));
    m = c.match(/^rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)/);
    if (m) return [m[1], m[2], m[3]].map(Number);
    return null;
  }
  function lum(rgb) {
    const a = rgb.map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2];
  }
  function ratio(f, b) { const L1 = lum(f), L2 = lum(b); return (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05); }
  function styleProp(el, prop) {
    const s = el.getAttribute && el.getAttribute('style');
    if (!s) return null;
    const m = s.match(new RegExp('(?:^|;)\\s*' + prop + '\\s*:\\s*([^;]+)', 'i'));
    return m ? m[1].trim() : null;
  }
  function inheritedStyle(el, prop, stop) {
    for (let n = el; n && n !== stop; n = n.parentElement) { const v = styleProp(n, prop); if (v) return v; }
    return null;
  }

  function analyzeHtml(html, key) {
    const doc = new DOMParser().parseFromString('<div id="ca-root">' + (html || '') + '</div>', 'text/html');
    const root = doc.getElementById('ca-root');
    root.querySelectorAll('script,style').forEach((e) => e.remove());
    const f = [];
    const add = (rule, detail, el) => f.push({ rule, key, detail: clean(detail).slice(0, 200), snippet: el ? clean((el.outerHTML || '').slice(0, 160)) : '' });

    // Headings
    const hs = [...root.querySelectorAll('h1,h2,h3,h4,h5,h6')];
    let prev = 1;
    hs.forEach((h) => {
      const lvl = +h.tagName[1];
      const txt = h.textContent.trim();
      if (!txt) add('A04', 'empty ' + h.tagName, h);
      if (h.tagName === 'H1') add('A03', 'h1 inside page body (Canvas title is the h1)', h);
      else if (lvl > prev + 1) add('A03', `heading jumps h${prev} -> h${lvl}: "${txt.slice(0, 60)}"`, h);
      prev = lvl;
    });
    // Fake headings
    root.querySelectorAll('p').forEach((p) => {
      const t = p.textContent.trim();
      if (!t || t.length > 80) return;
      const only = p.children.length === 1 && /^(STRONG|B)$/.test(p.children[0].tagName) && p.children[0].textContent.trim() === t;
      const fs = styleProp(p, 'font-size') || (p.children[0] && styleProp(p.children[0], 'font-size'));
      const big = fs && (/(\d+)pt/.test(fs) ? parseFloat(fs) >= 14 : /(\d+)px/.test(fs) ? parseFloat(fs) >= 18 : false);
      if (only || big) add('A05', `bold/large paragraph used as heading: "${t.slice(0, 60)}"`, p);
    });
    // Images
    const imgs = [...root.querySelectorAll('img')];
    imgs.forEach((img) => {
      if (!img.hasAttribute('alt')) { add('A01', 'img missing alt: ' + (img.getAttribute('src') || '').split('/').pop(), img); return; }
      const alt = img.getAttribute('alt').trim();
      if (alt === '') return; // marked decorative: confirm manually that it really is decorative
      if (/\.(png|jpe?g|gif|svg|webp)$/i.test(alt) || /^(image|picture|graphic|photo|img|screenshot|untitled)\b/i.test(alt) || alt.length > 150)
        add('A02', 'suspect alt text: "' + alt.slice(0, 80) + '"', img);
    });
    // Links
    const links = [...root.querySelectorAll('a[href]')];
    const byText = {};
    links.forEach((a) => {
      const t = (a.textContent || '').replace(/\s+/g, ' ').trim();
      const href = a.getAttribute('href') || '';
      const aria = a.getAttribute('aria-label') || a.getAttribute('title') || (a.querySelector('img[alt]') && a.querySelector('img[alt]').getAttribute('alt')) || '';
      if (!t && !aria.trim()) add('A21', 'link with no accessible name -> ' + href, a);
      else if (VAGUE.test(t) || /^https?:\/\//i.test(t)) add('A06', `vague link text "${t.slice(0, 60)}"`, a);
      if (t) { (byText[t.toLowerCase()] = byText[t.toLowerCase()] || new Set()).add(href.split(/[?#]/)[0]); }
      if (/\.(pdf|docx?|pptx?|xlsx?)(\b|$)/i.test(href) || /\/files\/\d+/.test(href)) add('A16', 'document link: ' + (t || href).slice(0, 80), a);
    });
    Object.entries(byText).forEach(([t, set]) => { if (set.size > 1 && t.length < 40) add('A07', `"${t}" points to ${set.size} different destinations`); });
    // Tables
    root.querySelectorAll('table').forEach((tb) => {
      const rows = tb.querySelectorAll('tr').length;
      const cols = tb.querySelector('tr') ? tb.querySelector('tr').children.length : 0;
      const layout = tb.getAttribute('role') === 'presentation' || rows <= 1 || cols <= 1 || tb.querySelector('table');
      if (layout && tb.getAttribute('role') !== 'presentation') add('A10', `table likely used for layout (${rows}x${cols})`, tb);
      if (!layout) {
        if (!tb.querySelector('th')) add('A08', `data table without header cells (${rows}x${cols})`, tb);
        if (!tb.querySelector('caption')) add('A09', 'data table without caption', tb);
      }
    });
    // Contrast + color-only + underline + font size
    root.querySelectorAll('[style]').forEach((el) => {
      const c = styleProp(el, 'color');
      const txt = el.textContent.trim();
      if (c && txt) {
        const fg = parseColor(c);
        const bg = parseColor(inheritedStyle(el, 'background-color', root) || inheritedStyle(el, 'background', root) || '#ffffff');
        if (fg && bg) {
          const r = ratio(fg, bg);
          const fs = inheritedStyle(el, 'font-size', root) || '';
          const px = /px/.test(fs) ? parseFloat(fs) : /pt/.test(fs) ? parseFloat(fs) * 1.333 : 16;
          const bold = /bold|[6-9]00/.test(inheritedStyle(el, 'font-weight', root) || '') || !!el.closest('strong,b,h1,h2,h3,h4');
          const large = px >= 24 || (bold && px >= 18.66);
          if (r < (large ? 3 : 4.5)) add('A11', `contrast ${r.toFixed(2)}:1 (${c} on ${bg ? 'rgb(' + bg.join(',') + ')' : 'white'}) "${txt.slice(0, 40)}"`, el);
        }
      }
      const td = styleProp(el, 'text-decoration') || styleProp(el, 'text-decoration-line');
      if (td && /underline/i.test(td) && !el.closest('a')) add('A13', `underline on non-link: "${txt.slice(0, 40)}"`, el);
      const fs2 = styleProp(el, 'font-size');
      if (fs2 && ((/px/.test(fs2) && parseFloat(fs2) < 12) || (/pt/.test(fs2) && parseFloat(fs2) < 9) || (/em/.test(fs2) && parseFloat(fs2) < 0.75))) add('A18', `small font ${fs2}: "${txt.slice(0, 40)}"`, el);
    });
    root.querySelectorAll('u').forEach((u) => { if (!u.closest('a')) add('A13', `<u> on non-link: "${u.textContent.trim().slice(0, 40)}"`, u); });
    const plain = root.textContent.replace(/\s+/g, ' ');
    const cm = plain.match(/\b(in|highlighted in|marked in|shown in|items? in) (red|green|blue|yellow|orange|purple)\b/i);
    if (cm) add('A12', `possible color-only meaning: "${cm[0]}"`);
    // Iframes / media
    root.querySelectorAll('iframe').forEach((fr) => {
      if (!fr.getAttribute('title')) add('A14', 'iframe without title: ' + (fr.getAttribute('src') || '').split(/[?#]/)[0], fr);
      if (/youtube|vimeo|kaltura|instructuremedia|media_objects|panopto|studio|loom|wistia/i.test(fr.getAttribute('src') || '')) add('A15', 'embedded media: confirm accurate captions/transcript', fr);
    });
    root.querySelectorAll('video,audio,[data-media-type],a.instructure_inline_media_comment').forEach((m) => add('A15', 'media element: confirm captions/transcript', m));
    root.querySelectorAll('blink,marquee').forEach((m) => add('A19', 'blinking/moving text', m));
    root.querySelectorAll('img[src$=".gif"]').forEach((m) => add('A19', 'animated GIF? confirm it stops within 5s or has controls', m));
    // Fake lists
    root.querySelectorAll('p').forEach((p) => {
      const lines = p.innerHTML.split(/<br\s*\/?>/i).map((x) => x.replace(/<[^>]+>/g, '').trim()).filter(Boolean);
      if (lines.length >= 2 && lines.filter((l) => /^([-•*·]|\d+[.)])\s/.test(l)).length >= 2) add('A22', 'manual bullets/numbers instead of list markup', p);
    });
    // Long blocks
    const words = plain.trim() ? plain.trim().split(' ').length : 0;
    if (words > 300 && hs.length === 0) add('A17', `${words} words with no headings`);
    root.querySelectorAll('p').forEach((p) => { const w = p.textContent.trim().split(/\s+/).length; if (w > 150) add('A17', `paragraph of ${w} words`, p); });

    // Summary for digest
    const outline = hs.map((h) => h.tagName.toLowerCase() + ' ' + h.textContent.trim().slice(0, 50)).slice(0, 12);
    const linkList = links.map((a) => ({ text: (a.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 80), href: clean((a.getAttribute('href') || '').split(/[?#]/)[0]) }));
    // Plain text with light structure
    root.querySelectorAll('li').forEach((li) => li.prepend('• '));
    root.querySelectorAll('h2,h3,h4,h5,h6').forEach((h) => h.prepend('## '));
    root.querySelectorAll('p,li,h2,h3,h4,h5,h6,tr,div,br').forEach((e) => e.append('\n'));
    root.querySelectorAll('td,th').forEach((e) => e.append(' | '));
    const text = clean(root.textContent.replace(/[ \t]+/g, ' ').replace(/\n\s*\n+/g, '\n').trim());
    return { findings: f, words, outline, links: linkList, images: imgs.length, text };
  }

  // ---------- Extract ----------
  CA.extract = async function (courseId) {
    courseId = courseId || (location.pathname.match(/courses\/(\d+)/) || [])[1];
    if (!courseId) return 'No course id. Call CA.extract(<id>) on a page of the Canvas host.';
    const base = '/api/v1/courses/' + courseId;
    const d = { source: 'canvas-api', host: location.host, course_id: +courseId, extracted_at: new Date().toISOString(), errors: [] };
    const note = (x, label) => { if (x && x.error) { d.errors.push(label + ': HTTP ' + x.error); return label === 'course' ? {} : []; } return x; };
    d.course = note(await getOne(base + '?include[]=syllabus_body&include[]=term'), 'course');
    d.tabs = note(await getAll(base + '/tabs'), 'tabs');
    d.front_page = note(await getOne(base + '/front_page'), 'front_page');
    let mods = note(await getAll(base + '/modules?include[]=items&include[]=content_details'), 'modules');
    for (const m of mods) { if (!m.items && m.items_url) m.items = note(await getAll(m.items_url.replace(/^https?:\/\/[^/]+/, '')), 'module items'); }
    d.modules = mods;
    const pagesList = await getAll(base + '/pages?include[]=body');
    if (pagesList.error) {
      // Students (or hidden Pages tab) get 404 on the list: fetch each page referenced by modules + the front page instead.
      d.errors.push('pages list: HTTP ' + pagesList.error + ' (fell back to module-linked pages)');
      const urls = new Set(mods.flatMap((m) => (m.items || []).filter((i) => i.type === 'Page' && i.page_url).map((i) => i.page_url)));
      if (d.front_page && d.front_page.url) urls.add(d.front_page.url);
      d.pages = [];
      for (const u of urls) { const p = await getOne(base + '/pages/' + u); if (!p.error) d.pages.push(p); else d.errors.push('page ' + u + ': HTTP ' + p.error); }
    } else d.pages = pagesList;
    // some instances omit body on list: backfill
    for (const p of d.pages) { if (p.body == null && p.url) { const full = await getOne(base + '/pages/' + p.url); if (!full.error) p.body = full.body; } }
    d.assignments = note(await getAll(base + '/assignments?include[]=rubric_settings'), 'assignments');
    d.assignment_groups = note(await getAll(base + '/assignment_groups'), 'assignment_groups');
    d.discussions = note(await getAll(base + '/discussion_topics'), 'discussions');
    d.announcements = note(await getAll(base + '/discussion_topics?only_announcements=true'), 'announcements');
    const quizList = await getAll(base + '/quizzes');
    if (quizList.error) {
      d.quizzes = [];
      const qids = mods.flatMap((m) => (m.items || []).filter((i) => i.type === 'Quiz').map((i) => i.content_id));
      for (const q of qids) { const x = await getOne(base + '/quizzes/' + q); if (!x.error) d.quizzes.push(x); }
      if (qids.length) d.errors.push('quiz list: HTTP ' + quizList.error + ' (fell back to module-linked quizzes)');
    } else d.quizzes = quizList;
    d.files = note(await getAll(base + '/files'), 'files');
    d.external_tools = note(await getAll(base + '/external_tools'), 'external_tools');
    CA.data = d;
    CA.normalize();
    const n = CA.norm;
    return `extracted "${clean(d.course.name)}": ${n.modules.length} modules, ${n.items.length} content items (${n.items.filter((i) => i.published).length} published), ${d.files.length || 0} files, errors: ${d.errors.length ? d.errors.join('; ') : 'none'}`;
  };

  // ---------- Normalize into the shared schema (see references/access-and-ingestion.md §4) ----------
  CA.normalize = function () {
    const d = CA.data;
    const items = [];
    const push = (type, id, title, html, extra) => items.push(Object.assign({ key: type + ':' + id, type, id, title: clean(title), html: html || '' }, extra || {}));
    (d.pages || []).forEach((p) => push('page', p.url, p.title, p.body, { published: !!p.published, front_page: !!p.front_page, updated_at: p.updated_at }));
    (d.assignments || []).forEach((a) => push('assignment', a.id, a.name, a.description, {
      published: !!a.published, points: a.points_possible, due_at: a.due_at, submission_types: a.submission_types, group_id: a.assignment_group_id,
      quiz_type: a.is_quiz_assignment ? 'classic' : (a.submission_types || []).includes('external_tool') && /quiz/i.test(JSON.stringify(a.external_tool_tag_attributes || '')) ? 'new_quizzes' : null,
      discussion: !!a.discussion_topic,
      rubric: (a.rubric || []).map((c) => ({ description: clean(c.description), points: c.points, long: clean(c.long_description || ''), ratings: (c.ratings || []).map((r) => ({ description: clean(r.description), points: r.points, long: clean(r.long_description || '') })) })),
      rubric_title: a.rubric_settings ? clean(a.rubric_settings.title) : null }));
    (d.discussions || []).forEach((t) => { if (!t.assignment_id) push('discussion', t.id, t.title, t.message, { published: !!t.published, graded: false }); else push('discussion', t.id, t.title, t.message, { published: !!t.published, graded: true, assignment_id: t.assignment_id }); });
    (d.quizzes || []).forEach((q) => push('quiz', q.id, q.title, q.description, { published: !!q.published, points: q.points_possible, time_limit: q.time_limit, allowed_attempts: q.allowed_attempts, question_count: q.question_count, due_at: q.due_at }));
    (d.announcements || []).forEach((t) => push('announcement', t.id, t.title, t.message, { published: true, posted_at: t.posted_at }));
    if (d.course && d.course.syllabus_body) push('syllabus', 'syllabus', 'Syllabus', d.course.syllabus_body, { published: true });
    const modules = (d.modules || []).map((m) => ({ id: m.id, name: clean(m.name), position: m.position, published: m.published !== false,
      items: (m.items || []).map((i) => ({ type: i.type, title: clean(i.title), indent: i.indent, published: i.published !== false,
        ref: i.type === 'Page' ? 'page:' + i.page_url : i.type === 'Assignment' ? 'assignment:' + i.content_id : i.type === 'Discussion' ? 'discussion:' + i.content_id : i.type === 'Quiz' ? 'quiz:' + i.content_id : i.type === 'File' ? 'file:' + i.content_id : i.type === 'ExternalUrl' || i.type === 'ExternalTool' ? 'url:' + clean((i.external_url || '').split(/[?#]/)[0]) : null })) }));
    const inModule = new Set(modules.flatMap((m) => m.items.map((i) => i.ref)).filter(Boolean));
    items.forEach((it) => { it.in_module = inModule.has(it.key) || it.type === 'syllabus' || it.type === 'announcement' || !!it.front_page; });
    CA.norm = {
      schema: 'course-architect/course-1', source: d.source, host: d.host, course_id: d.course_id, extracted_at: d.extracted_at,
      course: { name: clean(d.course.name), code: clean(d.course.course_code), term: d.course.term ? clean(d.course.term.name) : null, default_view: d.course.default_view,
        apply_group_weights: !!d.course.apply_assignment_group_weights, front_page: d.front_page && d.front_page.url ? 'page:' + d.front_page.url : null },
      tabs: (d.tabs || []).map((t) => ({ label: clean(t.label), hidden: !!t.hidden, visibility: t.visibility })),
      assignment_groups: (d.assignment_groups || []).map((g) => ({ id: g.id, name: clean(g.name), weight: g.group_weight })),
      files: (d.files || []).map((f) => ({ id: f.id, name: clean(f.display_name), type: f['content-type'], size: f.size, locked: !!f.locked, hidden: !!f.hidden })),
      external_tools: (d.external_tools || []).map((t) => ({ name: clean(t.name), domain: t.domain })),
      modules, items, errors: d.errors,
    };
    return 'normalized ' + items.length + ' items';
  };

  // ---------- Analyze ----------
  CA.analyze = function (opts) {
    opts = opts || {};
    const n = CA.norm;
    if (!n) return 'run CA.extract first';
    const studentOnly = opts.includeUnpublished ? () => true : (it) => it.published && it.in_module;
    const all = [];
    n.items.forEach((it) => {
      const r = analyzeHtml(it.html, it.key);
      it.words = r.words; it.outline = r.outline; it.links = r.links; it.images = r.images; it.text = r.text;
      it.flags = r.findings.map((x) => x.rule);
      if (studentOnly(it)) all.push(...r.findings);
    });
    // Structure checks
    const S = [];
    const addS = (rule, detail) => S.push({ rule, detail: clean(detail) });
    const tabsVisible = n.tabs.filter((t) => !t.hidden).map((t) => t.label);
    if (!n.course.front_page && n.course.default_view === 'wiki') addS('S01', 'Home set to Front Page but no front page found');
    if (n.course.default_view !== 'wiki') addS('S02', `Home page view is "${n.course.default_view}" (not a designed front page)`);
    const first = n.modules[0];
    if (first && !/start|orient|welcome|begin|getting started/i.test(first.name)) addS('S03', `First module "${first.name}" isn't a Start Here/Orientation module`);
    n.modules.forEach((m) => {
      const titles = m.items.map((i) => i.title);
      if (m.items.length && !/overview|introduction|intro\b|start/i.test(titles[0] || '') && !/start|orient|resource|support/i.test(m.name)) addS('S04', `Module "${m.name}" doesn't open with an overview (first item: "${titles[0] || '—'}")`);
      if (m.items.length && !titles.some((t) => /wrap|summary|recap|review|conclusion|next steps/i.test(t)) && !/start|orient|resource|support/i.test(m.name)) addS('S05', `Module "${m.name}" has no wrap-up/summary item`);
      titles.forEach((t) => { if (/^untitled|^new page|^copy of/i.test(t)) addS('S06', `Non-descriptive item title "${t}" in "${m.name}"`); });
      const dup = titles.filter((t, i) => titles.indexOf(t) !== i); if (dup.length) addS('S07', `Duplicate item titles in "${m.name}": ${[...new Set(dup)].join('; ')}`);
      if (!m.published) addS('S08', `Unpublished module "${m.name}"`);
    });
    const orphan = n.items.filter((i) => i.type === 'page' && i.published && !i.in_module);
    if (orphan.length) addS('S09', `${orphan.length} published pages not in any module (reachable only by link or Pages tab): ${orphan.slice(0, 8).map((o) => o.title).join('; ')}`);
    if (tabsVisible.length > 10) addS('S10', `${tabsVisible.length} visible navigation tabs: ${tabsVisible.join(', ')}`);
    const graded = n.items.filter((i) => i.type === 'assignment' && i.published);
    const noRubric = graded.filter((a) => !(a.rubric && a.rubric.length) && !a.quiz_type && !(a.submission_types || []).includes('online_quiz'));
    if (noRubric.length) addS('S11', `${noRubric.length} published assignments/graded discussions without a rubric: ${noRubric.slice(0, 10).map((a) => a.title).join('; ')}`);
    const thinRubric = graded.filter((a) => a.rubric && a.rubric.length && a.rubric.some((c) => (c.ratings || []).length < 3 || (c.ratings || []).some((r) => !r.long && !/\w{4,}.*\w{4,}/.test(r.description))));
    if (thinRubric.length) addS('S12', `Rubrics with <3 levels or empty level descriptors: ${thinRubric.slice(0, 10).map((a) => a.title).join('; ')}`);
    const noDue = graded.filter((a) => !a.due_at);
    if (noDue.length) addS('S13', `${noDue.length} published graded items without a due date: ${noDue.slice(0, 10).map((a) => a.title).join('; ')}`);
    if (!n.course.apply_group_weights) addS('S14', 'Assignment-group weighting is off (fine for points-based grading; confirm it matches the syllabus)');
    else { const tot = n.assignment_groups.reduce((s, g) => s + (g.weight || 0), 0); if (Math.round(tot) !== 100) addS('S15', `Assignment-group weights total ${tot}%`); }
    const timed = n.items.filter((i) => i.type === 'quiz' && i.time_limit);
    if (timed.length) addS('S16', `${timed.length} timed quizzes (check they're flagged in advance with an accommodation path): ${timed.slice(0, 8).map((q) => q.title + ' (' + q.time_limit + ' min)').join('; ')}`);
    const docs = n.files.filter((f) => /pdf|word|presentation|powerpoint|spreadsheet|excel/i.test(f.type || '') && !f.hidden);
    if (docs.length) addS('S17', `${docs.length} document files (PDF/Office) need accessibility checks; ${n.files.filter((f) => /pdf/i.test(f.type || '')).length} PDFs`);
    CA.findings = { a11y: all, structure: S };
    const counts = {}; all.forEach((x) => (counts[x.rule] = (counts[x.rule] || 0) + 1));
    return 'a11y findings: ' + JSON.stringify(counts) + ' | structure findings: ' + S.length;
  };

  // ---------- Digest and display ----------
  CA.digest = function () {
    const n = CA.norm;
    const lines = [];
    lines.push(`COURSE: ${n.course.name} | code ${n.course.code} | term ${n.course.term || '—'} | home view: ${n.course.default_view} | front page: ${n.course.front_page || '—'}`);
    lines.push('VISIBLE TABS: ' + n.tabs.filter((t) => !t.hidden).map((t) => t.label).join(', '));
    lines.push('ASSIGNMENT GROUPS: ' + n.assignment_groups.map((g) => `${g.name}${n.course.apply_group_weights ? ' ' + g.weight + '%' : ''}`).join('; '));
    lines.push('EXTERNAL TOOLS: ' + (n.external_tools.map((t) => t.name).join('; ') || 'none listed / no access'));
    lines.push('');
    const byKey = Object.fromEntries(n.items.map((i) => [i.key, i]));
    n.modules.forEach((m) => {
      lines.push(`## MODULE ${m.position}: ${m.name}${m.published ? '' : ' [UNPUBLISHED]'}`);
      m.items.forEach((mi) => {
        const it = mi.ref && byKey[mi.ref];
        const bits = [];
        if (it) {
          bits.push(it.words + 'w');
          if (it.points != null) bits.push(it.points + 'pts');
          if (it.due_at) bits.push('due ' + it.due_at.slice(0, 10));
          if (it.rubric && it.rubric.length) bits.push('rubric ' + it.rubric.length + 'crit/' + Math.min(...it.rubric.map((c) => (c.ratings || []).length)) + '+lvls');
          if (it.flags && it.flags.length) bits.push('flags ' + [...new Set(it.flags)].join(','));
          if (it.outline && it.outline.length) bits.push('H: ' + it.outline.slice(0, 6).join(' / '));
        }
        lines.push(`${'  '.repeat((mi.indent || 0) + 1)}- [${mi.type}] ${mi.title}${mi.published ? '' : ' [unpub]'}${mi.ref ? '  {' + mi.ref + '}' : ''}${bits.length ? '  (' + bits.join('; ') + ')' : ''}`);
      });
    });
    const loose = n.items.filter((i) => !i.in_module && i.published && i.type !== 'announcement');
    if (loose.length) { lines.push(''); lines.push('## PUBLISHED, NOT IN A MODULE'); loose.forEach((i) => lines.push(`  - [${i.type}] ${i.title} {${i.key}} (${i.words || 0}w)`)); }
    const ann = n.items.filter((i) => i.type === 'announcement');
    lines.push(''); lines.push(`## ANNOUNCEMENTS: ${ann.length}` + (ann.length ? ' (latest: ' + ann.slice(0, 3).map((a) => a.title).join('; ') + ')' : ''));
    return lines.join('\n');
  };

  CA.findingsText = function () {
    const F = CA.findings; const out = [];
    out.push('STRUCTURE'); F.structure.forEach((s) => out.push(`${s.rule} ${s.detail}`));
    out.push(''); out.push('ACCESSIBILITY (student-facing items)');
    const byRule = {}; F.a11y.forEach((x) => (byRule[x.rule] = byRule[x.rule] || []).push(x));
    Object.keys(byRule).sort().forEach((r) => { out.push(`-- ${r} (${byRule[r].length})`); byRule[r].slice(0, 25).forEach((x) => out.push(`   ${x.key} :: ${x.detail}`)); if (byRule[r].length > 25) out.push(`   … ${byRule[r].length - 25} more`); });
    return out.join('\n');
  };

  CA.allText = function () { return CA.norm.items.filter((i) => i.published).map((i) => `\n=== {${i.key}} [${i.type}] ${i.title}\n${i.text || ''}${i.rubric && i.rubric.length ? '\nRUBRIC: ' + i.rubric.map((c) => `${c.description} (${c.points}): ` + c.ratings.map((r) => `${r.description} ${r.points}${r.long ? ' - ' + r.long : ''}`).join(' | ')).join('\n') : ''}`).join(''); };

  CA.show = function (what, a, b) {
    let txt = '';
    if (what === 'digest') txt = CA.digest();
    else if (what === 'findings') txt = CA.findingsText();
    else if (what === 'item') { const it = CA.norm.items.find((i) => i.key === a); txt = it ? `{${it.key}} [${it.type}] ${it.title}\n${it.text}` + (it.rubric && it.rubric.length ? '\nRUBRIC:\n' + it.rubric.map((c) => `${c.description} (${c.points}): ` + c.ratings.map((r) => `${r.description} ${r.points}${r.long ? ' - ' + r.long : ''}`).join(' | ')).join('\n') : '') : 'no item ' + a; }
    else if (what === 'all') txt = CA.allText().slice(a || 0, (a || 0) + (b || 40000));
    else if (what === 'autojson') txt = JSON.stringify({ a11y: CA.findings.a11y.map((x) => ({ rule: x.rule, key: x.key, detail: x.detail })), structure: CA.findings.structure }).slice(a || 0, (a || 0) + (b || 40000));
    else if (what === 'file') txt = CA._fileText || 'run await CA.docx(<fileId>) first';
    else if (what === 'json') { const slim = JSON.parse(JSON.stringify(CA.norm)); slim.items.forEach((i) => { delete i.text; }); txt = JSON.stringify(slim).slice(a || 0, (a || 0) + (b || 40000)); }
    txt = clean(txt).replace(/[=&](?=\S)/g, (m) => (m === '=' ? '＝' : '＆'));
    document.body.innerHTML = '';
    const el = document.createElement('article'); el.style.whiteSpace = 'pre-wrap'; el.textContent = txt; document.body.appendChild(el);
    return 'showing ' + what + ' (' + txt.length + ' chars). Now call get_page_text.';
  };

  // Read a linked course .docx in-page (native zip + DecompressionStream; no external libraries).
  CA.docx = async function (fileId) {
    const f = await getOne('/api/v1/files/' + fileId);
    if (f.error) return 'file ' + fileId + ': HTTP ' + f.error;
    const buf = new Uint8Array(await fetch(f.url, { credentials: 'same-origin' }).then((r) => r.arrayBuffer()));
    const dv = new DataView(buf.buffer);
    let e = buf.length - 22; while (e > 0 && dv.getUint32(e, true) !== 0x06054b50) e--;
    const n = dv.getUint16(e + 10, true); let p = dv.getUint32(e + 16, true);
    for (let i = 0; i < n; i++) {
      const method = dv.getUint16(p + 10, true), csize = dv.getUint32(p + 20, true), fl = dv.getUint16(p + 28, true), xl = dv.getUint16(p + 30, true), cl = dv.getUint16(p + 32, true), off = dv.getUint32(p + 42, true);
      const name = new TextDecoder().decode(buf.slice(p + 46, p + 46 + fl));
      if (name === 'word/document.xml') {
        const lfl = dv.getUint16(off + 26, true), lxl = dv.getUint16(off + 28, true);
        const data = buf.slice(off + 30 + lfl + lxl, off + 30 + lfl + lxl + csize);
        const xml = method === 0 ? new TextDecoder().decode(data) : await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text();
        CA._fileText = clean(f.display_name + '\n' + xml.replace(/<\/w:p>/g, '\n').replace(/<\/w:tc>/g, ' | ').replace(/<[^>]+>/g, '').replace(/&amp;/g, 'and').replace(/\n\s*\n+/g, '\n'));
        return 'read ' + clean(f.display_name) + ' (' + CA._fileText.length + ' chars). CA.show("file") then get_page_text.';
      }
      p += 46 + fl + xl + cl;
    }
    return 'not a .docx (no word/document.xml). For PDFs open the canvadoc_session_url and read .textLayer.';
  };

  CA.download = function () {
    const blob = new Blob([JSON.stringify(CA.norm, null, 1)], { type: 'application/json' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'course-' + CA.norm.course_id + '.json'; document.body.appendChild(a); a.click();
    return 'download started: course-' + CA.norm.course_id + '.json';
  };

  return 'course-architect CA ' + CA.version + ' loaded';
})();
