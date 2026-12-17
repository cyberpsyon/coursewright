/* Signal Map: constellation progress built from the scenes. Needs <ol class="constellation"> in the top bar. */
(function () {
  var L = window.Lesson, list = document.querySelector(".constellation");
  if (!list) return;
  var items = L.scenes.map(function (s, i) {
    var li = document.createElement("li"), a = document.createElement("a"), h = s.querySelector("h1,h2");
    a.href = "#" + s.id;
    a.setAttribute("aria-label", (i + 1) + ". " + (h ? h.textContent.replace(/\s+/g, " ").trim() : s.id));
    li.appendChild(a); list.appendChild(li); return li;
  });
  function mark(idx) {
    items.forEach(function (li, i) {
      if (i <= idx) li.classList.add("lit");
      if (i === idx) li.firstChild.setAttribute("aria-current", "step"); else li.firstChild.removeAttribute("aria-current");
    });
  }
  L.on(function (type, d) { if (type === "scene") mark(d); if (type === "ready") mark(L.state.index); });
})();
