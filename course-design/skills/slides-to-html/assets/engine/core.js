/* slides-to-html lesson engine 2.0 — scroll page + present mode.
   No network, no innerHTML with data. Public API: window.Lesson (see references/presentation-engine.md). */
(function () {
  "use strict";
  var doc = document.documentElement;
  doc.classList.add("js");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var scenes = $$(".scene");
  var registry = {};
  var state = { presenting: false, index: 0 };
  var listeners = [];

  function store(key, val) { try { if (val === undefined) return localStorage.getItem(key); localStorage.setItem(key, val); } catch (e) { return null; } }
  function emit(type, detail) { listeners.forEach(function (fn) { try { fn(type, detail); } catch (e) {} }); }
  function el(tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; }
  function clear(node) { while (node && node.firstChild) node.removeChild(node.firstChild); }

  function stepsOf(scene) {
    return $$("[data-step]", scene).sort(function (a, b) { return (+a.dataset.step) - (+b.dataset.step); });
  }
  scenes.forEach(function (s) { stepsOf(s).forEach(function (x, i) { x.style.setProperty("--i", i); }); });

  /* ---------- theme ---------- */
  var themeBtns = $$("[data-action='theme']");
  function setTheme(t) {
    doc.setAttribute("data-theme", t);
    themeBtns.forEach(function (b) { b.setAttribute("aria-pressed", t === "light" ? "true" : "false"); });
    store("lesson-theme", t); emit("theme", t);
  }
  setTheme(store("lesson-theme") === "light" ? "light" : (doc.getAttribute("data-theme") || "dark"));
  themeBtns.forEach(function (b) { b.addEventListener("click", function () { setTheme(doc.getAttribute("data-theme") === "light" ? "dark" : "light"); }); });

  /* ---------- scroll mode: reveal scenes, progress, story stages ---------- */
  var bar = $(".progress-bar");
  var seenObs = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("is-seen"); emit("seen", e.target); } });
  }, { threshold: 0, rootMargin: "0px 0px -25% 0px" });
  scenes.forEach(function (s) { seenObs.observe(s); });

  var storyObs = new IntersectionObserver(function (entries) {
    if (state.presenting) return;
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      var scene = e.target.closest(".scene");
      setStage(scene, e.target.dataset.state);
      $$("[data-state]", scene).forEach(function (x) { if (!x.hasAttribute("data-stage")) x.classList.toggle("is-active", x === e.target); });
    });
  }, { rootMargin: "-45% 0px -45% 0px" });
  $$(".scene [data-state]:not([data-stage])").forEach(function (x) { storyObs.observe(x); });

  function setStage(scene, val) {
    var stage = scene && $("[data-stage]", scene);
    if (stage && val && stage.dataset.state !== val) {
      stage.dataset.state = val;
      var cap = $(".stage-caption", scene), step = $("[data-state='" + val + "']:not([data-stage])", scene);
      if (cap && step) cap.textContent = step.dataset.caption || "";
      emit("stage", { scene: scene, state: val });
    }
  }

  var mainEl = $("main");
  function scroller() { return state.presenting ? mainEl : window; }
  function currentByScroll() {
    var best = 0, mid = window.innerHeight * 0.4;
    scenes.forEach(function (s, i) { if (s.getBoundingClientRect().top <= mid) best = i; });
    return best;
  }
  function onScroll() {
    var sc = scroller(), max, pos;
    if (sc === window) { max = doc.scrollHeight - window.innerHeight; pos = window.scrollY; }
    else { max = sc.scrollHeight - sc.clientHeight; pos = sc.scrollTop; }
    var pct = max > 0 ? Math.min(1, pos / max) : 0;
    if (bar) bar.style.width = (pct * 100).toFixed(1) + "%";
    var idx = currentByScroll();
    if (!state.presenting && idx !== state.index) { state.index = idx; emit("scene", idx); updateNotes(); }
    emit("progress", pct);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  if (mainEl) mainEl.addEventListener("scroll", onScroll, { passive: true });

  /* ---------- present mode ---------- */
  var hud = $(".present-hud"), hudCount = hud && $(".count", hud);
  var presentBtns = $$("[data-action='present']");
  function revealCount(scene) { return stepsOf(scene).filter(function (s) { return s.classList.contains("is-on"); }).length; }
  function showSteps(scene, n) {
    var steps = stepsOf(scene), last = null;
    steps.forEach(function (s, i) {
      var on = i < n; s.classList.toggle("is-on", on);
      if (on) { last = s; s.removeAttribute("inert"); } else if (state.presenting) s.setAttribute("inert", "");
    });
    $$("[data-until]", scene).forEach(function (u) { var gone = state.presenting && n >= +u.dataset.until; u.classList.toggle("is-handed-off", gone); if (gone) u.setAttribute("inert", ""); else u.removeAttribute("inert"); });
    var withState = steps.slice(0, n).filter(function (s) { return s.dataset.state; });
    if (withState.length) setStage(scene, withState[withState.length - 1].dataset.state);
    else { var first = $("[data-state]:not([data-stage])", scene); if (first) setStage(scene, first.dataset.state); }
    var story = $$(".story-step", scene);
    story.forEach(function (st, i) { st.classList.toggle("is-latest", last ? st === last : i === 0); });
    emit("steps", { scene: scene, shown: n, total: steps.length, last: last });
  }
  function updateHud() {
    if (!hudCount) return;
    var s = scenes[state.index], total = stepsOf(s).length;
    hudCount.textContent = (state.index + 1) + " / " + scenes.length + (total ? "  ·  step " + revealCount(s) + "/" + total : "");
  }
  function go(i, revealAll) {
    i = Math.max(0, Math.min(scenes.length - 1, i));
    state.index = i;
    var s = scenes[i];
    if (state.presenting) {
      scenes.forEach(function (x) { x.classList.toggle("is-current-present", x === s); });
      showSteps(s, revealAll ? stepsOf(s).length : 0);
      s.classList.add("is-seen");
      updateHud();
    }
    s.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
    if (s.id && history.replaceState) { try { history.replaceState(null, "", "#" + s.id); } catch (e) {} }
    updateNotes();
    emit("scene", i);
  }
  function next() {
    var s = scenes[state.index], n = revealCount(s), total = stepsOf(s).length;
    if (n < total) { showSteps(s, n + 1); updateHud(); } else if (state.index < scenes.length - 1) go(state.index + 1, false);
  }
  function prev() {
    var s = scenes[state.index], n = revealCount(s);
    if (n > 0) { showSteps(s, n - 1); updateHud(); } else if (state.index > 0) go(state.index - 1, true);
  }
  function setPresenting(on) {
    var idx = currentByScroll();
    state.presenting = on;
    doc.classList.toggle("is-presenting", on);
    presentBtns.forEach(function (b) { b.setAttribute("aria-pressed", on ? "true" : "false"); });
    if (hud) hud.hidden = !on;
    if (on) go(idx, false);
    else {
      scenes.forEach(function (x) {
        x.classList.remove("is-current-present");
        stepsOf(x).forEach(function (st) { st.classList.add("is-on"); st.removeAttribute("inert"); });
        $$("[data-until]", x).forEach(function (u) { u.classList.remove("is-handed-off"); u.removeAttribute("inert"); });
      });
      scenes[state.index].scrollIntoView({ behavior: "auto", block: "start" });
    }
    emit("present", on);
  }
  presentBtns.forEach(function (b) { b.addEventListener("click", function () { setPresenting(!state.presenting); }); });

  /* ---------- speaker notes (instructor build only: aside.notes exists) ---------- */
  var notesBtn = $("[data-action='notes']"), drawer = $(".notes-drawer");
  var hasNotes = !!$(".scene aside.notes");
  if (notesBtn) notesBtn.hidden = !hasNotes;
  function updateNotes() {
    if (!drawer || drawer.hidden) return;
    var body = $(".notes-body", drawer); clear(body);
    var src = $("aside.notes", scenes[state.index]);
    if (src) $$(":scope > *", src).forEach(function (c) { body.appendChild(c.cloneNode(true)); });
    else body.appendChild(el("p", "muted", "No notes for this scene."));
  }
  function toggleNotes(force) {
    if (!drawer || !hasNotes) return;
    var open = force !== undefined ? force : drawer.hidden;
    drawer.hidden = !open;
    if (notesBtn) notesBtn.setAttribute("aria-pressed", open ? "true" : "false");
    updateNotes();
  }
  if (notesBtn) notesBtn.addEventListener("click", function () { toggleNotes(); });

  /* ---------- fullscreen (optional; never required) ---------- */
  var fsBtn = $("[data-action='fullscreen']");
  var fsOK = !!(doc.requestFullscreen && document.fullscreenEnabled !== false);
  if (fsBtn) fsBtn.hidden = !fsOK;
  function toggleFs() {
    if (!fsOK) return;
    try { if (document.fullscreenElement) document.exitFullscreen(); else doc.requestFullscreen().catch(function () {}); } catch (e) {}
  }
  if (fsBtn) fsBtn.addEventListener("click", toggleFs);

  /* ---------- keyboard (guarded) ---------- */
  function inControl(t) { return t && t.closest && t.closest("input,select,textarea,[contenteditable],[data-native-keys],[role='slider']"); }
  function onButton(t) { return t && t.closest && t.closest("button,a,summary"); }
  document.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target, k = e.key;
    if (t && t.closest && t.closest("input[type='text'],input[type='number'],input:not([type]),textarea,[contenteditable]")) return;
    if (k === "p" || k === "P") { setPresenting(!state.presenting); e.preventDefault(); return; }
    if (k === "t" || k === "T") { setTheme(doc.getAttribute("data-theme") === "light" ? "dark" : "light"); return; }
    if (k === "n" || k === "N") { toggleNotes(); return; }
    if (k === "f" || k === "F") { toggleFs(); return; }
    if (k === "Escape" && drawer && !drawer.hidden) { toggleNotes(false); return; }
    if (!state.presenting) return;
    if (k === "Escape") { setPresenting(false); return; }
    var ctl = inControl(t), btn = onButton(t);
    if ((k === "ArrowRight" || k === "ArrowDown") && !ctl) { next(); e.preventDefault(); }
    else if ((k === "ArrowLeft" || k === "ArrowUp") && !ctl) { prev(); e.preventDefault(); }
    else if (k === "PageDown") { next(); e.preventDefault(); }
    else if (k === "PageUp") { prev(); e.preventDefault(); }
    else if (k === " " && !ctl && !btn) { e.shiftKey ? prev() : next(); e.preventDefault(); }
    else if (k === "Home" && !ctl) { go(0, false); e.preventDefault(); }
    else if (k === "End" && !ctl) { go(scenes.length - 1, true); e.preventDefault(); }
  });

  /* ---------- in-page links jump in either mode ---------- */
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href^='#']");
    if (!a) return;
    var target = document.getElementById(a.getAttribute("href").slice(1));
    var i = scenes.indexOf(target);
    if (i >= 0) {
      e.preventDefault(); go(i, !state.presenting);
      var h = $("h1,h2", target); if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
    }
  });

  /* ---------- components ---------- */
  function register(name, init) { registry[name] = init; }
  function feedback(fb, ok, head, why) {
    clear(fb);
    if (ok === null) delete fb.dataset.ok; else fb.dataset.ok = String(ok);
    fb.appendChild(document.createTextNode(head));
    if (why) fb.appendChild(el("span", "why", why));
  }
  function resetButtons(root, api) { $$("[data-action='reset'],button[type='reset']", root).forEach(function (b) { b.addEventListener("click", function () { setTimeout(api.reset, 0); }); }); return api; }

  // Multiple-choice check. Correct option: input[data-correct]. Per-option rationale: data-feedback.
  // Instructor-held (student build without keys): no option has data-correct -> acknowledges only.
  register("check", function (root) {
    var fb = $(".feedback", root);
    var keyed = !!$("input[data-correct]", root);
    root.addEventListener("submit", function (e) {
      e.preventDefault();
      var picked = $("input:checked", root);
      $$(".choice", root).forEach(function (c) { c.classList.remove("is-correct", "is-wrong"); });
      if (!picked) { feedback(fb, false, "Pick an answer first."); return; }
      if (!keyed) { feedback(fb, null, "Answer locked in.", "Your instructor will go over this one."); emit("check", { root: root, ok: null }); return; }
      var ok = picked.hasAttribute("data-correct");
      picked.closest(".choice").classList.add(ok ? "is-correct" : "is-wrong");
      feedback(fb, ok, ok ? "✓ Correct." : "✗ Not quite.", picked.dataset.feedback || "");
      emit("check", { root: root, ok: ok });
    });
    var api = { reset: function () { $$(".choice", root).forEach(function (c) { c.classList.remove("is-correct", "is-wrong"); }); $$("input", root).forEach(function (i) { i.checked = false; }); clear(fb); delete fb.dataset.ok; } };
    root.addEventListener("reset", function () { setTimeout(api.reset, 0); });
    return api;
  });

  // Prediction: commit a choice, then the outcome ([data-outcome]) is shown.
  register("prediction", function (root) {
    var fb = $(".feedback", root), out = $("[data-outcome]", root), commit = $("[data-action='commit']", root);
    commit.addEventListener("click", function () {
      var picked = $("input:checked", root);
      if (!picked) { feedback(fb, false, "Make a prediction first."); return; }
      $$("input", root).forEach(function (i) { i.disabled = true; });
      feedback(fb, null, "Locked in: " + picked.closest("label").textContent.trim(), "Now compare it with what actually happens.");
      if (out) { out.hidden = false; }
      emit("prediction", { root: root, value: picked.value });
    });
    return resetButtons(root, { reset: function () { $$("input", root).forEach(function (i) { i.disabled = false; i.checked = false; }); clear(fb); if (out) out.hidden = true; } });
  });

  // Classification: .classify-item[data-answer] with a <select>; hints in data-hint.
  register("classification", function (root) {
    var fb = $(".feedback", root);
    $("[data-action='check']", root).addEventListener("click", function () {
      var items = $$(".classify-item", root), right = 0;
      items.forEach(function (it) {
        var sel = $("select", it), res = $(".result", it), ok = sel.value === it.dataset.answer;
        if (ok) right++;
        it.dataset.ok = String(ok);
        res.textContent = ok ? "✓ Correct" : (sel.value ? "✗ " + (it.dataset.hint || "Try again") : "Choose a category");
      });
      feedback(fb, right === items.length, right + " of " + items.length + " correct.", right === items.length ? "" : "Fix the ones marked ✗ and check again.");
    });
    return resetButtons(root, { reset: function () { $$(".classify-item", root).forEach(function (it) { $("select", it).value = ""; $(".result", it).textContent = ""; delete it.dataset.ok; }); clear(fb); } });
  });

  // Completion: inputs with data-answer="a|b" (case and spacing ignored). Optional [data-action='solution'].
  register("completion", function (root) {
    var fb = $(".feedback", root);
    function norm(v) { return String(v).trim().replace(/\s+/g, " ").toLowerCase(); }
    $("[data-action='check']", root).addEventListener("click", function () {
      var inputs = $$("input[data-answer]", root), right = 0;
      inputs.forEach(function (inp) {
        var ok = inp.dataset.answer.split("|").map(norm).indexOf(norm(inp.value)) >= 0;
        if (ok) right++;
        inp.setAttribute("aria-invalid", ok ? "false" : "true");
        var r = inp.parentNode.querySelector(".result"); if (r) r.textContent = ok ? "✓" : "✗";
      });
      feedback(fb, right === inputs.length, right + " of " + inputs.length + " correct.");
    });
    var sol = $("[data-action='solution']", root);
    if (sol) sol.addEventListener("click", function () { $$("input[data-answer]", root).forEach(function (inp) { inp.value = inp.dataset.answer.split("|")[0]; }); feedback(fb, null, "Solution shown.", "Work back through why each value fits."); });
    return resetButtons(root, { reset: function () { $$("input[data-answer]", root).forEach(function (inp) { inp.value = ""; inp.removeAttribute("aria-invalid"); var r = inp.parentNode.querySelector(".result"); if (r) r.textContent = ""; }); clear(fb); } });
  });

  // Comparison toggle: buttons[aria-pressed][data-target] show one panel at a time.
  register("toggle", function (root) {
    var btns = $$("button[data-target]", root);
    function show(b) {
      btns.forEach(function (x) { var on = x === b; x.setAttribute("aria-pressed", on ? "true" : "false"); var p = document.getElementById(x.dataset.target); if (p) p.hidden = !on; });
    }
    btns.forEach(function (b) { b.addEventListener("click", function () { show(b); }); });
    show(btns.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; })[0] || btns[0]);
    return { reset: function () { show(btns[0]); } };
  });

  // Flip card: .card-front (button) and .card-back (inert until flipped).
  register("flip", function (root) {
    var front = $(".card-front", root), back = $(".card-back", root);
    var backBtn = el("button", "flip-back", "↺ Flip back"); backBtn.type = "button"; back.appendChild(backBtn);
    function set(on, focus) {
      root.classList.toggle("is-flipped", on);
      front.setAttribute("aria-expanded", on ? "true" : "false");
      back.inert = !on; front.inert = on;
      if (focus) (on ? backBtn : front).focus({ preventScroll: true });
    }
    front.addEventListener("click", function () { set(true, true); });
    backBtn.addEventListener("click", function () { set(false, true); });
    set(false, false);
    return { reset: function () { set(false, false); } };
  });

  // Peek: a button reveals a hidden region (aria-controls). Generic show/hide with state.
  register("peek", function (root) {
    var btn = $("[data-action='peek']", root), target = document.getElementById(btn.getAttribute("aria-controls"));
    var closed = btn.textContent, open = btn.dataset.openLabel || "Hide";
    function set(on) { root.classList.toggle("is-open", on); btn.setAttribute("aria-expanded", on ? "true" : "false"); btn.textContent = on ? open : closed; if (target && !root.hasAttribute("data-peek-css")) target.hidden = !on; }
    btn.addEventListener("click", function () { set(!root.classList.contains("is-open")); });
    set(false);
    return { reset: function () { set(false); } };
  });

  // Branching scenario: JSON {start, nodes:{id:{text, evidence?, choices:[{label, short?, tone?, to}], end?, tone?, title?}}}
  register("scenario", function (root) {
    var data = JSON.parse($("script[type='application/json']", root).textContent);
    var stage = $(".scn-stage", root), pathEl = $(".scn-path", root), path = [];
    function render(id, focus) {
      var node = data.nodes[id];
      clear(stage);
      var box = el("div", reduce ? "" : "scn-enter");
      if (node.end) { var end = el("div", "scn-end"); end.dataset.tone = node.tone || "good"; end.appendChild(el("strong", null, node.title || "")); box.appendChild(end); }
      var p = el("p", "scn-text", node.text); p.tabIndex = -1; box.appendChild(p);
      if (node.evidence) box.appendChild(el("pre", "scn-evidence", node.evidence));
      var ul = el("ul", "scn-choices");
      (node.choices || []).forEach(function (c) {
        var li = el("li"), b = el("button", null, c.label); b.type = "button";
        b.addEventListener("click", function () { path.push({ label: c.short || c.label, tone: c.tone }); render(c.to, true); });
        li.appendChild(b); ul.appendChild(li);
      });
      if (node.end) {
        var li2 = el("li"), r = el("button", null, "↺ Replay the scenario"); r.type = "button";
        r.addEventListener("click", function () { path = []; render(data.start, true); });
        li2.appendChild(r); ul.appendChild(li2);
      }
      box.appendChild(ul); stage.appendChild(box);
      clear(pathEl); pathEl.appendChild(el("li", null, "start"));
      path.forEach(function (s) { var li = el("li", null, s.label); if (s.tone) li.dataset.tone = s.tone; pathEl.appendChild(li); });
      if (focus) p.focus({ preventScroll: true });
      emit("scenario", { root: root, node: id, end: !!node.end, tone: node.tone });
    }
    render(data.start, false);
    return { reset: function () { path = []; render(data.start, false); } };
  });

  function boot() {
    $$("[data-component]").forEach(function (root) {
      var init = registry[root.dataset.component];
      if (init) { try { root._api = init(root) || {}; } catch (err) { if (window.console) console.error("component " + root.dataset.component, err); } }
      else if (window.console) console.warn("No component registered for " + root.dataset.component);
    });
    var hash = location.hash.slice(1), target = hash && document.getElementById(hash);
    if (target && scenes.indexOf(target) >= 0) state.index = scenes.indexOf(target);
    $$("[data-stage]").forEach(function (st) {
      var sc = st.closest(".scene"), v = st.dataset.state; st.dataset.state = "";
      setStage(sc, v || ((($("[data-state]:not([data-stage])", sc)) || {}).dataset || {}).state);
    });
    if (/[?&]present=1/.test(location.search)) setPresenting(true);
    onScroll();
    emit("ready", state);
  }

  window.Lesson = {
    version: "2.0", register: register, go: go, next: next, prev: prev, state: state, scenes: scenes,
    on: function (fn) { listeners.push(fn); }, present: setPresenting, setTheme: setTheme, notes: toggleNotes,
    reducedMotion: reduce, el: el
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
