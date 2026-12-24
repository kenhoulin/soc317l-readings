// Level sorter (chapter 03): one survey question at a time, the reader answers up to three
// yes/no questions (order? equal steps? true zero?) and the widget names the level of measurement
// and what it allows. Vanilla JS, no dependencies, no network, nothing stored.
// Usage: <div class="ch03-level-sorter"></div> plus this script (defer).
(function (global) {
  "use strict";

  // The three questions of section 3, asked in this order. Stop at the first "no".
  var QUESTIONS = [
    { name: "Question 1: order", text: "Can the answers be ranked from less to more of something?" },
    { name: "Question 2: equal steps", text: "Are the answers numbers in a unit, so that every step of 1 is the same size?" },
    { name: "Question 3: true zero", text: "Does 0 mean none of the thing?" }
  ];

  var LEVELS = {
    nominal: { name: "Nominal", says: "The answers are names. You can say two people are the same or different, and nothing more.",
               use: "Count the answers. They have no order, and there is nothing to add." },
    ordinal: { name: "Ordinal", says: "The answers have an order, but the steps between them are not known to be equal.",
               use: "Count the answers and put them in order. You cannot say how much more." },
    interval: { name: "Interval", says: "The answers are numbers with equal steps, but 0 is only a point on the scale. It does not mean none.",
                use: "Count, put in order, and add and subtract. You can say how much more, but not how many times more." },
    ratio: { name: "Ratio", says: "The answers are numbers with equal steps, and 0 means none.",
             use: "Count, put in order, add and subtract, and say \"twice as much.\"" }
  };

  // key: the right answer to each question that gets asked (true = yes). why: one line per step.
  // "Music census" items describe a column of the 2022 Austin Music Census and "Music & Mental Health" items a column
  // of that survey (see "About the data" in section 4); the others are cases marked as not from either.
  var ITEMS = [
    { source: "Music census, variable Housing", q: "Are you a homeowner, a renter, or something else?",
      a: "Homeowner; Renter; Other", level: "nominal", key: [false],
      why: ["No. A renter is not more or less than a homeowner. You could rank them by housing security, but that would be a different question. As asked, the answers name kinds of housing."] },
    { source: "Music census, variable StayInAustin", q: "Do you plan to stay in Austin?",
      a: "Definitely No; Maybe No; Unsure; Maybe Yes; Definitely Yes", level: "ordinal", key: [true, false],
      why: ["Yes. Each choice is a stronger plan to stay than the one before it.",
            "No. The answers are words, not numbers in a unit. Nobody knows whether the step from \"Unsure\" to \"Maybe Yes\" is as big as the step from \"Maybe Yes\" to \"Definitely Yes.\""] },
    { source: "Music census, variable DistanceMiles", q: "How far is your home from downtown Austin, in miles?",
      a: "A number of miles from 0 up", level: "ratio", key: [true, true, true],
      why: ["Yes. 5 miles is farther than 2 miles.",
            "Yes. The unit is one mile, and every extra mile adds the same distance.",
            "Yes. 0 miles means no distance from downtown at all, so 6 miles really is twice as far as 3."] },
    { source: "Not from either dataset", q: "What number is on your favorite Longhorn's jersey?",
      a: "A whole number from 0 to 99", level: "nominal", key: [false],
      why: ["No. The answers are digits, but number 11 does not have more of anything than number 7. A jersey number is a name."] },
    { source: "Music census, variable YearsExperience", q: "How many years have you worked in music?",
      a: "Less than 3; 3 to 5; 6 to 10; More than 10", level: "ordinal", key: [true, false],
      why: ["Yes. The choices run from the least experience to the most.",
            "No. The answers are ranges of years, not numbers of years. You know who has worked longer, not how much longer."] },
    { source: "Not from either dataset", q: "What was the temperature at kickoff, in degrees Fahrenheit?",
      a: "A number such as 68 or 101", level: "interval", key: [true, true, false],
      why: ["Yes. 101 degrees is hotter than 68.",
            "Yes. A degree is a fixed unit. Going from 68 to 69 is the same step as going from 100 to 101.",
            "No. 0 degrees Fahrenheit is cold, but it is not \"no temperature.\" So 100 degrees is not twice as hot as 50."] },
    { source: "Music & Mental Health survey, variable Primary streaming service", q: "Which streaming service do you use the most?",
      a: "Spotify; YouTube Music; Apple Music; Pandora; Other streaming service; I do not use a streaming service",
      level: "nominal", key: [false],
      why: ["No. Spotify is not more or less than Apple Music. The services are different, and that is all."] },
    { source: "Music & Mental Health survey, variable Anxiety", q: "How would you rate your anxiety?",
      a: "0 to 10", level: "ordinal", key: [true, false],
      why: ["Yes. A 7 means more anxiety than a 2.",
            "No. This one is tempting, because the answers are digits. But the digits are only ranked choices from 0 to 10. Nothing says the step from 1 to 2 is as big as the step from 8 to 9, or that two people mean the same thing by a 7."] },
    { source: "Music & Mental Health survey, variable Hours per day", q: "How many hours a day do you listen to music?",
      a: "A number of hours, such as 3 or 1.5", level: "ratio", key: [true, true, true],
      why: ["Yes. 4 hours is more than 1 hour.",
            "Yes. The unit is one hour, and every hour is the same size.",
            "Yes. 0 hours means no listening at all, so 6 hours is twice as many as 3."] },
    { source: "Not from either dataset", q: "How many hours a week do you spend on social media?",
      a: "Less than 1 hour; 1 to 7 hours; More than 7 hours", level: "ordinal", key: [true, false],
      why: ["Yes. Each choice means more hours than the one before.",
            "No. The topic is hours, but the answer is one of three bins, not a number of hours. You know who spends more, not how much more."] },
    { source: "Music & Mental Health survey, variable Frequency [Rock]", q: "How often do you listen to rock music?",
      a: "Never; Rarely; Sometimes; Very frequently", level: "ordinal", key: [true, false],
      why: ["Yes. Each choice means more listening than the one before.",
            "No. The answers are words, not numbers in a unit. Nobody knows whether \"Rarely\" to \"Sometimes\" is the same step as \"Sometimes\" to \"Very frequently.\""] },
    { source: "Not from either dataset", q: "What time did you wake up this morning?",
      a: "A clock time such as 7:15 a.m.", level: "interval", key: [true, true, false],
      why: ["Yes. 9:00 is later than 7:00.",
            "Yes. An hour is a fixed unit, so 7:00 to 8:00 is the same step as 10:00 to 11:00.",
            "No. Midnight is only where the clock starts counting. Waking at 10:00 is not \"twice as late\" as waking at 5:00."] }
  ];

  // The method itself: answers is a list of booleans in question order (shorter if it stopped early).
  function levelFor(answers) {
    if (!answers[0]) return "nominal";
    if (!answers[1]) return "ordinal";
    if (!answers[2]) return "interval";
    return "ratio";
  }

  // Every item's answer key must lead to the level it claims, and stop where the method stops.
  function selfCheck() {
    var problems = [];
    for (var i = 0; i < ITEMS.length; i++) {
      var it = ITEMS[i], k = it.key;
      if (levelFor(k) !== it.level) problems.push("item " + (i + 1) + ": key leads to " + levelFor(k) + ", not " + it.level);
      if (k.length !== it.why.length) problems.push("item " + (i + 1) + ": key and why differ in length");
      var stop = k.indexOf(false);
      var want = stop === -1 ? 3 : stop + 1;
      if (k.length !== want) problems.push("item " + (i + 1) + ": key has " + k.length + " steps, the method asks " + want);
      if (!LEVELS[it.level]) problems.push("item " + (i + 1) + ": unknown level");
    }
    return problems;
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { ITEMS: ITEMS, QUESTIONS: QUESTIONS, LEVELS: LEVELS, levelFor: levelFor, selfCheck: selfCheck };
  }
  global.__ch03LevelSorter = { ITEMS: ITEMS, QUESTIONS: QUESTIONS, LEVELS: LEVELS, levelFor: levelFor, selfCheck: selfCheck };
  if (typeof document === "undefined") return;

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }

  // In the PDF the widget is hidden (see the css) and this note is printed in its place.
  // tools/make_pdfs.py sets window.__PAGE_URL__ just before printing; pick it up when it arrives.
  function printNote(root) {
    var note = el("div", { "class": "print-widget-note" });
    note.appendChild(el("strong", null, "This section has an interactive exercise."));
    note.appendChild(document.createTextNode(" Open it on the course reading site: "));
    var link = el("a", { "class": "print-url" });
    note.appendChild(link);
    function setUrl(u) {
      if (!u) return;
      link.setAttribute("href", u);
      link.textContent = u;
    }
    if (/^https?:$/.test(location.protocol)) setUrl(location.href.split("#")[0]);
    try {
      var current = global.__PAGE_URL__;
      if (current) setUrl(current);
      Object.defineProperty(global, "__PAGE_URL__", {
        configurable: true,
        get: function () { return current; },
        set: function (v) { current = v; setUrl(v); }
      });
    } catch (e) { /* the note still prints, without the address */ }
    root.parentNode.insertBefore(note, root);
  }

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    printNote(root);
    var uid = "ls" + Math.floor(Math.random() * 1e6);
    var order = [], pos = 0, step = 0, turnsWrong = 0, clean = 0, done = 0, itemWrong = false;

    var head = el("div", { "class": "ls-head" });
    var counter = el("p", { "class": "ls-counter" });
    var score = el("p", { "class": "ls-score" });
    head.appendChild(counter); head.appendChild(score);

    var card = el("div", { "class": "ls-card", tabindex: "-1", id: uid + "-card" });
    var src = el("p", { "class": "ls-source" });
    var qtext = el("p", { "class": "ls-q" });
    var atext = el("p", { "class": "ls-a" });
    card.appendChild(src); card.appendChild(qtext); card.appendChild(atext);

    var ask = el("fieldset", { "class": "ls-ask" });
    var legend = el("legend");
    var yes = el("button", { type: "button", "class": "btn ls-btn" }, "Yes");
    var no = el("button", { type: "button", "class": "btn ls-btn" }, "No");
    ask.appendChild(legend); ask.appendChild(yes); ask.appendChild(no);

    var trailTitle = el("p", { "class": "ls-trail-title" }, "Your path so far");
    var trail = el("ol", { "class": "ls-trail" });
    var result = el("div", { "class": "ls-result" });
    var nav = el("div", { "class": "ls-nav" });
    var next = el("button", { type: "button", "class": "btn ls-btn ls-next" }, "Next variable");
    var restart = el("button", { type: "button", "class": "btn ls-btn-plain" }, "Start over");
    nav.appendChild(next); nav.appendChild(restart);
    var status = el("div", { "class": "ls-status", role: "status", "aria-live": "polite" });

    root.appendChild(head); root.appendChild(card); root.appendChild(ask);
    root.appendChild(trailTitle); root.appendChild(trail); root.appendChild(result);
    root.appendChild(nav); root.appendChild(status);

    function item() { return ITEMS[order[pos]]; }

    function showScore() {
      score.textContent = "Sorted without a wrong turn: " + clean + " of " + done + " finished.";
    }

    function showStep() {
      legend.textContent = QUESTIONS[step].name + ". " + QUESTIONS[step].text;
      ask.hidden = false;
    }

    function showItem(moveFocus) {
      var it = item();
      step = 0; itemWrong = false;
      counter.textContent = "Variable " + (pos + 1) + " of " + ITEMS.length;
      src.textContent = it.source;
      qtext.textContent = it.q;
      atext.textContent = "Answer choices: " + it.a;
      while (trail.firstChild) trail.removeChild(trail.firstChild);
      trailTitle.hidden = true;
      result.hidden = true; result.textContent = "";
      next.hidden = true;
      showStep();
      showScore();
      status.textContent = "";
      if (moveFocus) card.focus();
    }

    function finishItem() {
      var it = item(), lv = LEVELS[it.level];
      done += 1;
      if (!itemWrong) clean += 1;
      ask.hidden = true;
      while (result.firstChild) result.removeChild(result.firstChild);
      result.appendChild(el("p", { "class": "ls-level" }, "Level of measurement: " + lv.name));
      result.appendChild(el("p", null, lv.says));
      result.appendChild(el("p", null, "What you may do: " + lv.use));
      result.hidden = false;
      showScore();
      var last = pos === ITEMS.length - 1;
      if (last) {
        result.appendChild(el("p", { "class": "ls-level" },
          "That was the last one. You sorted " + clean + " of " + ITEMS.length + " without a wrong turn."));
        next.hidden = true;
        status.textContent = lv.name + ". That was the last variable. You sorted " + clean + " of " + ITEMS.length + " without a wrong turn.";
        restart.focus();
      } else {
        next.hidden = false;
        status.textContent = "This variable is " + lv.name.toLowerCase() + ". " + lv.use;
        next.focus();
      }
    }

    function answer(saidYes) {
      var it = item();
      if (step >= it.key.length) return;
      var right = it.key[step] === saidYes;
      if (!right) { itemWrong = true; turnsWrong += 1; }
      var li = el("li");
      li.appendChild(el("strong", null, QUESTIONS[step].name + ". "));
      li.appendChild(document.createTextNode("You said " + (saidYes ? "yes" : "no") + ". "));
      // The explanations start with "Yes." or "No."; the verdict already says which, so drop it.
      var verdict = right ? "Right. " : "Not quite, the answer is " + (it.key[step] ? "yes" : "no") + ". ";
      var reason = it.why[step].replace(/^(Yes|No)\.\s+/, "");
      li.appendChild(el("span", { "class": right ? "ls-right" : "ls-wrong" }, verdict));
      li.appendChild(document.createTextNode(reason));
      trail.appendChild(li);
      trailTitle.hidden = false;
      var said = verdict + reason;
      var goesOn = it.key[step] && step < 2;
      step += 1;
      if (goesOn) {
        showStep();
        status.textContent = said + " Next: " + QUESTIONS[step].text;
      } else {
        finishItem();
        status.textContent = said + " " + status.textContent;
      }
    }

    function start(moveFocus) {
      order = [];
      for (var i = 0; i < ITEMS.length; i++) order.push(i);
      pos = 0; clean = 0; done = 0; turnsWrong = 0;
      showItem(moveFocus);
    }

    yes.addEventListener("click", function () { answer(true); });
    no.addEventListener("click", function () { answer(false); });
    next.addEventListener("click", function () {
      if (pos < ITEMS.length - 1) { pos += 1; showItem(true); }
    });
    restart.addEventListener("click", function () { start(true); });

    var problems = selfCheck();
    if (problems.length) {
      root.appendChild(el("p", { "class": "ls-wrong" }, "This exercise has an internal error: " + problems.join("; ")));
      return;
    }
    start(false);
  }

  function ready() {
    var roots = document.querySelectorAll(".ch03-level-sorter");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})(typeof window !== "undefined" ? window : globalThis);
