(function () {
  var doc = document.documentElement;
  var btns = document.querySelectorAll("[data-action='xray'],[data-action='xray-inline']");
  function setXray(on) {
    doc.classList.toggle("xray", on);
    Array.prototype.forEach.call(btns, function (b) {
      if (b.dataset.action === "xray") b.setAttribute("aria-pressed", on ? "true" : "false");
      else b.textContent = on ? "Turn off X-ray" : "Turn on X-ray";
    });
  }
  Array.prototype.forEach.call(btns, function (b) { b.addEventListener("click", function () { setXray(!doc.classList.contains("xray")); }); });
  document.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if ((e.key === "x" || e.key === "X") && !(e.target.closest && e.target.closest("input[type='text'],textarea"))) setXray(!doc.classList.contains("xray"));
  });
  var y = document.querySelector(".ruler-y");
  function readout() {
    var m = document.querySelector("main");
    var top = doc.classList.contains("is-presenting") ? m.scrollTop : window.scrollY;
    if (y) y.textContent = "y " + Math.round(top);
  }
  window.Lesson.on(function (type) { if (type === "progress") readout(); });
})();
