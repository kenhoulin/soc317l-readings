// Error explorer: one study, one slider. Moving the significance level changes the conclusion and trades
// Type I errors for Type II errors. Vanilla JS, no dependencies, no network, nothing stored.
// Usage: <div class="error-explorer"></div> plus this script (defer).
(function () {
  "use strict";

  // The study: 100 restaurants, sample average 88.2, null 90, population SD 8. Two-tailed p-value.
  var P = 0.024;
  // Misses in 100 studies when the true average is 88, for significance levels 0.01, 0.02, ... 0.10.
  // tools/chapters/ch10.py computes these again and stops the build if P or MISS is wrong.
  var MISS = [53, 43, 37, 33, 29, 27, 25, 23, 21, 20];
  var START = 5, PMAX = 0.12, BARMAX = 60, count = 0;

  function el(parent, tag, attrs, text) {
    var e = document.createElement(tag);
    for (var k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    return parent.appendChild(e);
  }

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // a fallback message, if any
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var id = "ee" + (++count) + "-alpha";

    el(root, "p", { "class": "ee-intro" }, "A study of restaurant inspection scores gets p = " + P + ".");

    var label = el(root, "label", { "for": id, "class": "ee-label" }, "Significance level: \u03b1 = ");
    var value = el(label, "span", { "aria-hidden": "true" });
    var slider = el(root, "input", { type: "range", id: id, min: "1", max: "10", step: "1", value: String(START), "class": "ee-slider" });
    slider.value = String(START);
    var ends = el(root, "div", { "class": "ee-ends", "aria-hidden": "true" });
    el(ends, "span", null, "0.01 (stricter)");
    el(ends, "span", null, "0.10 (less strict)");

    // 1. The conclusion: a strip of p-values, split at alpha. The sentence below it says the same thing.
    el(root, "p", { "class": "ee-head" }, "The conclusion");
    var strip = el(root, "div", { "class": "ee-strip", "aria-hidden": "true" });
    var line = el(strip, "div", { "class": "ee-alpha" });
    var band = el(strip, "div", { "class": "ee-band" });
    var zones = [el(band, "div", { "class": "ee-zone ee-reject" }), el(band, "div", { "class": "ee-zone ee-fail" })];
    var names = [el(zones[0], "span", null, "reject"), el(zones[1], "span", null, "fail to reject")];
    var mark = el(band, "div", { "class": "ee-mark" });
    var pLabel = el(strip, "div", { "class": "ee-p" }, "p = " + P);
    mark.style.left = pLabel.style.left = 100 * P / PMAX + "%";
    var decision = el(root, "p", { "class": "ee-decision" });
    var verdict = el(decision, "strong"), why = el(decision, "span");

    // 2. The trade-off: two bars on one scale.
    el(root, "p", { "class": "ee-head" }, "The chance of each mistake");
    function bar(cls, name, when) {
      var row = el(root, "div", { "class": "ee-row " + cls });
      var text = el(row, "p", { "class": "ee-name" });
      el(text, "strong", null, name);
      el(text, "span", null, when);
      var track = el(row, "div", { "class": "ee-track" });
      return { fill: el(track, "div", { "class": "ee-fill" }), num: el(track, "span", { "class": "ee-num" }) };
    }
    var one = bar("ee-one", "False alarm (Type I error)", " if the true average is 90");
    var two = bar("ee-two", "Miss (Type II error)", " if the true average is really 88");

    // For screen readers: one sentence, once the slider stops. Not shown.
    var status = el(root, "div", { "class": "ee-status", role: "status" }), timer = null;

    function set(b, n) {
      b.fill.style.width = "calc((100% - 8.5rem) * " + n / BARMAX + ")";
      b.num.textContent = n + " in 100 studies";
    }

    // Hide a zone's name when the zone is too narrow to hold it.
    function fit() {
      zones.forEach(function (z, i) { names[i].style.visibility = names[i].offsetWidth + 8 > z.clientWidth ? "hidden" : "visible"; });
    }

    function update(speak) {
      var i = +slider.value, alpha = i / 100, a = alpha.toFixed(2), reject = P < alpha, x = 100 * alpha / PMAX + "%";
      value.textContent = a;
      slider.setAttribute("aria-valuetext", a);
      line.textContent = "\u03b1 = " + a;
      line.style.left = "clamp(2.2rem, " + x + ", calc(100% - 2.2rem))";
      zones[0].style.width = x;
      verdict.textContent = reject ? "Reject the null." : "Fail to reject the null.";
      why.textContent = " " + P + " is " + (reject ? "" : "not ") + "less than " + a + ". If this is wrong, it is a " +
        (reject ? "false alarm." : "miss.");
      decision.className = "ee-decision " + (reject ? "ee-one" : "ee-two");
      set(one, i);
      set(two, MISS[i - 1]);
      fit();
      if (!speak) return;
      clearTimeout(timer);
      timer = setTimeout(function () {
        status.textContent = verdict.textContent + why.textContent + " False alarms: " + one.num.textContent +
          ". Misses: " + two.num.textContent + ".";
      }, 400);
    }

    slider.addEventListener("input", function () { update(true); });
    window.addEventListener("resize", fit);
    update(false);
  }

  function ready() { Array.prototype.forEach.call(document.querySelectorAll(".error-explorer"), init); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
