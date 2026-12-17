// Check-yourself quiz widget. No network access, no storage, no tracking.
(function () {
  "use strict";

  function init(root) {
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

    function check() {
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
    }

    button.addEventListener("click", check);
    var num = root.querySelector(".cy-input");
    if (num) {
      num.addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
          e.preventDefault();
          check();
        }
      });
    }
  }

  function ready() {
    var boxes = document.querySelectorAll(".check-yourself");
    for (var i = 0; i < boxes.length; i++) init(boxes[i]);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", ready);
  } else {
    ready();
  }
})();
