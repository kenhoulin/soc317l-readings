// Hypothesis sorter: one statement at a time, the reader says which kind of hypothesis it is
// (or that it is not one). Vanilla JS, no dependencies, no network, nothing stored.
// Usage: <div class="hyp-sorter"></div> plus this script (defer).
(function () {
  "use strict";

  var CHOICES = {
    nul: "Null hypothesis",
    nondir: "Research hypothesis, non-directional",
    dir: "Research hypothesis, directional",
    not: "Not a testable hypothesis about a population"
  };
  var ORDER = ["nul", "nondir", "dir", "not"];

  var ITEMS = [
    { s: "Among dogs adopted from a city shelter, the average wait is the same for black dogs and other dogs.", key: "nul",
      why: "It says there is no difference between the two groups in the whole population of adopted dogs. A statement of no difference is a null hypothesis." },
    { s: "Among dogs adopted from a city shelter, black dogs wait longer on average than other dogs.", key: "dir",
      why: "It predicts a difference and says which way it goes: the black dogs wait longer." },
    { s: "Among dogs adopted from a city shelter, the average wait differs between black dogs and other dogs.", key: "nondir",
      why: "It predicts a difference but does not say which group waits longer." },
    { s: "In our sample of 40 riders, the 801 was late more often than the 642.", key: "not",
      why: "It only describes the sample, so you can just count. A hypothesis makes a claim about a population you have not seen in full." },
    { s: "Among Austin renters, average rent is no different in neighborhoods with and without a rail stop.", key: "nul",
      why: "\u201cNo different\u201d is a claim of no difference among all Austin renters, so it is a null hypothesis." },
    { s: "Every UT student should foster a shelter dog.", key: "not",
      why: "This is an opinion about what ought to happen. No data could settle it." },
    { s: "First-generation students at Texas public universities work more paid hours per week, on average, than other students.", key: "dir",
      why: "It says which group is higher: first-generation students work more hours." },
    { s: "Among Texas adults, turnout differs between renters and homeowners.", key: "nondir",
      why: "It says turnout is not the same for the two groups, but not which group votes more." },
    { s: "Over the long run, restaurants in East Austin's 78702 average an inspection score of 90.", key: "nul",
      why: "It sets the population mean equal to one value. A null hypothesis can name a benchmark value such as 90 points." },
    { s: "Does the average price of a taco on South Congress differ from the price on Riverside?", key: "not",
      why: "It is a question, not a statement. It could become: \u201cThe average price of a taco on South Congress differs from the average price on Riverside.\u201d" }
  ];

  var count = 0;

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "hs" + (++count) + "-" + Math.floor(Math.random() * 1e6);
    var pos = 0, right = 0, done = 0;

    var head = el("div", { "class": "hs-head" });
    var counter = el("p", { "class": "hs-counter" });
    var score = el("p", { "class": "hs-score" });
    head.appendChild(counter); head.appendChild(score);

    var card = el("div", { "class": "hs-card", tabindex: "-1", id: uid + "-card" });
    var qtext = el("p", { "class": "hs-q" });
    card.appendChild(qtext);

    var ask = el("fieldset", { "class": "hs-ask", "aria-describedby": uid + "-card" });
    ask.appendChild(el("legend", null, "What kind of statement is this?"));
    var choiceButtons = ORDER.map(function (key) {
      var b = el("button", { type: "button", "class": "btn hs-btn" }, CHOICES[key]);
      b.addEventListener("click", function () { answer(key); });
      ask.appendChild(b);
      return b;
    });

    var result = el("div", { "class": "hs-result" });
    var nav = el("div", { "class": "hs-nav" });
    var next = el("button", { type: "button", "class": "btn hs-btn hs-next" }, "Next statement");
    var restart = el("button", { type: "button", "class": "btn hs-btn-plain" }, "Start over");
    nav.appendChild(next); nav.appendChild(restart);
    var status = el("div", { "class": "hs-status", role: "status", "aria-live": "polite" });

    [head, card, ask, result, nav, status].forEach(function (n) { root.appendChild(n); });

    function showScore() { score.textContent = "Score: " + right + " right of " + done + " answered."; }

    function showItem(moveFocus) {
      counter.textContent = "Statement " + (pos + 1) + " of " + ITEMS.length;
      qtext.textContent = ITEMS[pos].s;
      ask.hidden = false;
      result.hidden = true; result.textContent = "";
      next.hidden = true;
      status.textContent = "";
      showScore();
      if (moveFocus) card.focus();
    }

    function answer(key) {
      var it = ITEMS[pos], ok = key === it.key;
      done += 1;
      if (ok) right += 1;
      ask.hidden = true;
      while (result.firstChild) result.removeChild(result.firstChild);
      result.appendChild(el("p", null, "You picked: " + CHOICES[key] + "."));
      result.appendChild(el("p", { "class": ok ? "hs-right" : "hs-wrong" },
        ok ? "Right." : "Not quite. The answer is: " + CHOICES[it.key] + "."));
      result.appendChild(el("p", null, it.why));
      result.hidden = false;
      showScore();
      var said = (ok ? "Right: " : "Not quite, the answer is ") + CHOICES[it.key] + ". " + it.why;
      if (pos === ITEMS.length - 1) {
        var end = "That was the last one. You got " + right + " of " + ITEMS.length + " right.";
        result.appendChild(el("p", { "class": "hs-end" }, end));
        status.textContent = said + " " + end;
        restart.focus();
      } else {
        status.textContent = said;
        next.hidden = false;
        next.focus();
      }
    }

    function start(moveFocus) { pos = 0; right = 0; done = 0; showItem(moveFocus); }

    next.addEventListener("click", function () { if (pos < ITEMS.length - 1) { pos += 1; showItem(true); } });
    restart.addEventListener("click", function () { start(true); });
    start(false);
  }

  function ready() {
    var roots = document.querySelectorAll(".hyp-sorter");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
