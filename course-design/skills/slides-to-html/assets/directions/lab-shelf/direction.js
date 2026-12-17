/* Lab Shelf: envelope peek (lab-shelf styled) and the spring pull-out on shelf spines. Flip cards live in the core. */
(function () {
  var L = window.Lesson;
  L.register("envelope", function (root) {
    var btn = root.querySelector(".env-btn"), sheet = root.querySelector(".sheet");
    function set(open) {
      root.classList.toggle("is-open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.textContent = open ? "Put it back" : "Pull out the letter";
    }
    btn.addEventListener("click", function () { set(!root.classList.contains("is-open")); });
    set(false);
    return { reset: function () { set(false); } };
  });
  // pulling a notebook off the shelf: spring out, then travel to it
  Array.prototype.forEach.call(document.querySelectorAll(".shelf a"), function (a) {
    a.addEventListener("click", function () {
      a.classList.add("is-pulled");
      setTimeout(function () { a.classList.remove("is-pulled"); }, L.reducedMotion ? 0 : 650);
    });
  });
})();
