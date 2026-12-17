/* Deck-specific custom component for the email-authentication example: DMARC verdict simulator.
   Logic: DMARC passes if (SPF pass AND aligned) OR (DKIM pass AND aligned); on failure the policy decides. */
(function () {
  var L = window.Lesson;
  L.register("dmarc-sim", function (root) {
    function val(name) { var el = root.querySelector("input[name='" + name + "']:checked"); return el ? el.value : ""; }
    function row(key, ok, text) {
      var r = root.querySelector("[data-row='" + key + "']"); if (!r) return;
      r.dataset.ok = String(ok); r.querySelector(".val").textContent = text;
    }
    function update(e) {
      var spf = val("spf") === "pass", spfAl = val("spf-align") === "yes";
      var dkim = val("dkim") === "pass", dkimAl = val("dkim-align") === "yes";
      var policy = val("policy");
      var spfCounts = spf && spfAl, dkimCounts = dkim && dkimAl, dmarc = spfCounts || dkimCounts;
      row("spf", spfCounts, spf ? (spfAl ? "pass · aligned" : "pass · NOT aligned") : "fail");
      row("dkim", dkimCounts, dkim ? (dkimAl ? "pass · aligned" : "pass · NOT aligned") : "fail");
      row("dmarc", dmarc, dmarc ? "PASS" : "FAIL");
      var action, title, why;
      if (dmarc) { action = "deliver"; title = "Delivered to inbox"; why = (spfCounts && dkimCounts) ? "Both checks pass and align with the From domain." : "One aligned pass is enough. DMARC needs SPF or DKIM, not both."; }
      else if (policy === "none") { action = "monitor"; title = "Delivered anyway (p=none)"; why = "DMARC failed, but the domain owner only asked for reports. Monitoring mode protects no one yet."; }
      else if (policy === "quarantine") { action = "quarantine"; title = "Sent to spam/quarantine"; why = "DMARC failed and the domain owner asked receivers to treat it as suspicious."; }
      else { action = "reject"; title = "Rejected at the gateway"; why = "DMARC failed and the domain owner said reject. The message never reaches a user."; }
      if ((spf && !spfAl) || (dkim && !dkimAl)) why += " Note the trap: a check can pass for the attacker's own domain and still not count, because it isn't aligned with the visible From.";
      root.dataset.action = action;
      root.querySelector("[data-out='title']").textContent = title;
      root.querySelector("[data-out='why']").textContent = why;
      var box = root.querySelector(".sim-action");
      if (e && !L.reducedMotion) { box.classList.remove("bump"); void box.offsetWidth; box.classList.add("bump"); }
    }
    root.addEventListener("change", update);
    update();
    return { reset: function () { root.querySelector("form").reset(); update(); } };
  });

})();
