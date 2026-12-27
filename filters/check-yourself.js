// Check-yourself quiz widget. No network access, no tracking. Saves your answers in this browser only
// (localStorage, via window.SOC317Progress from site-progress.html); without it the widget works as before.
(function () {
  "use strict";

  // Reads a typed number. Returns { value, percent }, or null when the text is not one well-formed number.
  // Allowed: a leading ±, a sign, $, commas only as thousands separators, decimals, and a closing %.
  // The pages print negative numbers with the minus sign (U+2212); a pasted dash counts as a minus too.
  function parseAnswer(text) {
    var s = String(text).replace(/[\u2212\u2012\u2013\u2014]/g, "-").trim().replace(/^\u00b1\s*/, "");
    var m = /^([+-]?)\s*(\$?)\s*([+-]?)((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d*)?|\.\d+)\s*(%?)$/.exec(s);
    if (!m || (m[1] && m[3])) return null;
    var value = Number(m[4].replace(/,/g, ""));
    if (!isFinite(value)) return null;
    return { value: (m[1] || m[3]) === "-" ? -value : value, percent: m[5] === "%" };
  }

  // Loaded by node (tests): export the parser and stop, there is no page.
  if (typeof document === "undefined") {
    if (typeof module !== "undefined") module.exports = { parseAnswer: parseAnswer };
    return;
  }

  function init(root, qkey) {
    var P = window.SOC317Progress;
    var saving = !!(P && P.available && qkey);
    var type = root.getAttribute("data-type");
    var answer = root.getAttribute("data-answer");
    var tol = parseFloat(root.getAttribute("data-tolerance") || "0");
    var button = root.querySelector(".cy-button");
    var feedback = root.querySelector(".cy-feedback");
    var explain = root.querySelector(".cy-explain");
    var live = root.querySelector(".cy-result") || feedback;   // the status region (holds the verdict and the explanation)
    var pending = null;

    // Writes the verdict. A screen reader announces a status only when its text changes, so a second
    // "Not quite" would be silent: clear the text first, then write it a moment later. When saved answers
    // are restored on page load (quiet), write at once.
    function say(cls, message, quiet, after) {
      if (pending) { window.clearTimeout(pending); pending = null; }
      feedback.className = "cy-feedback " + cls;
      if (quiet) {
        feedback.textContent = message;
        if (after) after();
        return;
      }
      feedback.textContent = "";
      pending = window.setTimeout(function () {
        pending = null;
        feedback.textContent = message;
        if (after) after();
      }, 60);
    }

    // Removes the verdict and explanation: they belong to the answer that was checked.
    function clearResult() {
      if (pending) { window.clearTimeout(pending); pending = null; }
      feedback.className = "cy-feedback";
      feedback.textContent = "";
      explain.hidden = true;
    }

    // A message about the entry itself (empty, unreadable): nothing is graded.
    function ask(message, quiet) {
      clearResult();
      say("cy-wrong", message, quiet);
    }

    function show(ok, message, quiet) {
      say(ok ? "cy-correct" : "cy-wrong", message, quiet, function () {
        if (explain.textContent.trim() !== "") {
          explain.hidden = false;
        }
      });
    }

    function remember(patch) {
      if (saving) { try { P.setAnswer(qkey, patch); } catch (e) { /* ignore */ } }
    }

    function check(restoring, previousOK) {
      var ok;
      if (type === "num") {
        var input = root.querySelector(".cy-input");
        if (input.value.trim() === "") {
          ask("Enter a number first.", restoring === true);
          return;
        }
        var typed = parseAnswer(input.value);
        if (!typed) {
          ask("Enter one number only, without words or units.", restoring === true);
          return;
        }
        if (typed.percent && root.getAttribute("data-unit") !== "percent") {
          ask("Enter a number without a percent sign.", restoring === true);
          return;
        }
        ok = Math.abs(typed.value - parseFloat(String(answer).replace(/\u2212/g, "-"))) <= tol + 1e-12;
      } else {
        var chosen = root.querySelector("input[type=radio]:checked");
        if (!chosen) {
          ask("Choose an answer first.", restoring === true);
          return;
        }
        ok = chosen.value === answer;
      }
      show(ok, ok ? "Correct." : "Not quite. Read the explanation and try again.", restoring === true);
      // A revised key or tolerance can change the verdict on a saved answer.
      if (restoring !== true || ok !== previousOK) remember({ checked: true, ok: ok });
    }

    button.addEventListener("click", function () { check(); });
    var num = root.querySelector(".cy-input");
    var radios = root.querySelectorAll("input[type=radio]");
    for (var r = 0; r < radios.length; r++) {
      radios[r].addEventListener("change", function () {
        clearResult();
        remember({ val: this.value, checked: false, ok: false });
      });
    }
    if (num) {
      num.addEventListener("input", function () {
        clearResult();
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
        // Restoring is silent: the status region is switched off while the saved verdict is put back, so a
        // screen reader does not read out every restored answer when the page opens.
        if (restored && saved.checked === true) {
          live.setAttribute("aria-live", "off");
          check(true, saved.ok);
          window.setTimeout(function () { live.setAttribute("aria-live", "polite"); }, 1000);
        }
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
        // The key is the question text: the legend plus the table or list under it (.cy-more), which used to
        // sit inside the legend, so keys saved before that change still match.
        var q = boxes[j].querySelector(".cy-question");
        var m = boxes[j].querySelector(".cy-more");
        texts.push((q ? q.textContent : "") + (m ? " " + m.textContent : ""));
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
