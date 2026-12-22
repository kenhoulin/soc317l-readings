// Check-yourself quiz widget. No network access, no tracking. Saves your answers in this browser only
// (localStorage, via window.SOC317Progress from site-progress.html); without it the widget works as before.
(function () {
  "use strict";

  function init(root, qkey) {
    var P = window.SOC317Progress;
    var saving = !!(P && P.available && qkey);
    var type = root.getAttribute("data-type");
    var answer = root.getAttribute("data-answer");
    var tol = parseFloat(root.getAttribute("data-tolerance") || "0");
    var button = root.querySelector(".cy-button");
    var feedback = root.querySelector(".cy-feedback");
    var explain = root.querySelector(".cy-explain");

    function show(ok, message) {
      feedback.className = "cy-feedback " + (ok ? "cy-correct" : "cy-wrong");
      feedback.textContent = message;
      if (explain.textContent.trim() !== "") {
        explain.hidden = false;
      }
    }

    function remember(patch) {
      if (saving) { try { P.setAnswer(qkey, patch); } catch (e) { /* ignore */ } }
    }

    function check(restoring) {
      var ok;
      if (type === "num") {
        var input = root.querySelector(".cy-input");
        var raw = input.value.replace(/[,\s$%]/g, "");
        var value = parseFloat(raw);
        if (raw === "" || isNaN(value) || !isFinite(Number(raw))) {
          feedback.className = "cy-feedback cy-wrong";
          feedback.textContent = "Enter a number first.";
          return;
        }
        ok = Math.abs(value - parseFloat(answer)) <= tol + 1e-12;
      } else {
        var chosen = root.querySelector("input[type=radio]:checked");
        if (!chosen) {
          feedback.className = "cy-feedback cy-wrong";
          feedback.textContent = "Choose an answer first.";
          return;
        }
        ok = chosen.value === answer;
      }
      show(ok, ok ? "Correct." : "Not quite. Read the explanation and try again.");
      if (restoring !== true) remember({ checked: true, ok: ok });
    }

    button.addEventListener("click", function () { check(); });
    var num = root.querySelector(".cy-input");
    var radios = root.querySelectorAll("input[type=radio]");
    for (var r = 0; r < radios.length; r++) {
      radios[r].addEventListener("change", function () {
        remember({ val: this.value, checked: false, ok: false });
      });
    }
    if (num) {
      num.addEventListener("input", function () {
        remember({ val: num.value, checked: false, ok: false });
      });
      num.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
          e.preventDefault();
          check();
        }
      });
    }

    if (saving) {
      var saved = null;
      try { saved = P.getAnswer(qkey); } catch (e) { saved = null; }
      if (saved && typeof saved.val === "string" && saved.val !== "") {
        var restored = false;
        if (type === "num") {
          if (num) { num.value = saved.val; restored = true; }
        } else {
          for (var k = 0; k < radios.length; k++) {
            if (radios[k].value === saved.val) { radios[k].checked = true; restored = true; }
          }
        }
        // A saved choice that no longer matches an option is ignored, not re-checked.
        if (restored && saved.checked === true) check(true);
      }
    }
  }

  function ready() {
    var boxes = document.querySelectorAll(".check-yourself");
    var P = window.SOC317Progress;
    var keys = [];
    if (P && P.available) {
      var texts = [];
      for (var j = 0; j < boxes.length; j++) {
        var q = boxes[j].querySelector(".cy-question");
        texts.push(q ? q.textContent : "");
      }
      keys = P.qKeys(P.page(), texts);
      P.currentKeys = keys;
    }
    for (var i = 0; i < boxes.length; i++) init(boxes[i], keys[i]);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", ready);
  } else {
    ready();
  }
})();
