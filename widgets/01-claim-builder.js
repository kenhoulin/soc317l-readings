// Claim builder (chapter 01): nine MADE-UP monthly rents in one made-up West Campus building.
// The reader chooses a question, the data, a summary and how far the claim reaches. The widget
// computes the number, writes the claim as a sentence and judges each of the four steps.
// Vanilla JS, no dependencies, no network. Usage:
//   <div class="claim-builder"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  // Keep in step with RENTS in tools/chapters/ch01.py.
  var RENTS = [950, 1000, 1050, 1100, 1100, 1150, 1200, 1250, 3800];
  var AD = [true, true, true, false, false, false, false, false, false]; // the three in the ad

  var GROUPS = [
    { key: "question", legend: "1. Question", options: [
      { value: "typical", label: "What does a typical renter pay?" },
      { value: "perbed", label: "How much rent does the owner collect per bed?" },
      { value: "deal", label: "Is my rent a good deal?" } ] },
    { key: "data", legend: "2. Data", options: [
      { value: "all", label: "All nine beds in the building" },
      { value: "ad", label: "The three beds in the leasing office's ad" } ] },
    { key: "summary", legend: "3. Summary", options: [
      { value: "mean", label: "Mean (add up, divide by how many)" },
      { value: "median", label: "Median (the middle rent)" },
      { value: "lowest", label: "Lowest rent" } ] },
    { key: "claim", legend: "4. Claim is about", options: [
      { value: "building", label: "This building" },
      { value: "west", label: "All of West Campus" } ] }
  ];
  var YOURS = 1150;   // keep in step with YOURS in tools/chapters/ch01.py
  var START = { question: "typical", data: "all", summary: "mean", claim: "building" };

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }
  function svgEl(tag, attrs, text) {
    var e = document.createElementNS(SVGNS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function money(x) {
    var r = Math.round(x);
    return "$" + String(r).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  }

  // ---- the logic: number, sentence and a verdict for each step ---------------------------------
  function build(state) {
    var used = [];
    for (var i = 0; i < RENTS.length; i++) if (state.data === "all" || AD[i]) used.push(RENTS[i]);
    var n = used.length, total = 0;
    for (i = 0; i < n; i++) total += used[i];
    var sorted = used.slice().sort(function (a, b) { return a - b; });
    var mid = Math.floor(n / 2);
    var mean = total / n;
    var median = n % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
    var lowest = sorted[0], highest = sorted[n - 1];
    var value = state.summary === "mean" ? mean : state.summary === "median" ? median : lowest;
    var below = 0;
    for (i = 0; i < n; i++) if (used[i] < mean) below++;
    var same = Math.abs(mean - median) < 0.5;

    var where = state.claim === "building" ? "this building" : "West Campus";
    var sentence = state.question === "typical"
      ? "A typical renter in " + where + " pays about " + money(value) + " a month."
      : "Owners in " + where + " collect about " + money(value) + " per bed each month.";
    if (state.question === "perbed" && state.claim === "building") {
      sentence = "The owner of this building collects about " + money(value) + " per bed each month.";
    }
    if (state.question === "deal") {
      // No summary of these rents equals YOURS, so it is always above or below.
      sentence = "My " + money(YOURS) + " rent is " + (YOURS < value ? "a good deal" : "not a good deal") + " in " + where +
        ": it is " + (YOURS < value ? "below " : "above ") + money(value) + ".";
    }

    var steps = [];
    steps.push(state.question === "deal"
      ? { name: "Question", ok: false, why: "Good compared with what? A clear question names a group and a quantity." }
      : { name: "Question", ok: true, why: state.question === "typical"
          ? "Clear. It asks about a person: what one ordinary renter pays."
          : "Clear. It asks about money coming in: the total, shared out over the beds." });

    steps.push(state.data === "all"
      ? { name: "Data", ok: true, why: "All nine beds in the building are in. Nobody was left out." }
      : { name: "Data", ok: false, why: "Three beds, picked by the leasing office for its ad. They are the three cheapest, so they cannot stand for the whole building." });

    var s;
    // Mean and median only agree for the three rents in the ad, where the Data step has a Problem.
    var luck = state.data === "ad" ? ", and it does not repair the data" : "";
    if (state.summary === "lowest") {
      s = { ok: false, why: "The lowest rent, " + money(lowest) + ", describes one bed: the cheapest. It answers \"what is the least anyone pays?\", which is a different question." };
    } else if (state.question !== "perbed") {   // "deal" compares your rent with what other renters pay
      if (state.summary === "median") {
        s = { ok: true, why: "The median is the middle rent. It sits in the middle: at least half pay this or less, and at least half pay this or more. That is what \"typical\" asks for." };
        if (state.question === "deal") s.why = "The median is the middle rent, a fair mark to compare one renter's rent with.";
      } else if (same) {
        s = { ok: true, why: "For these " + n + " rents the mean and the median are both " + money(mean) + ", so the choice of summary makes no difference here. That is luck, not a rule" + luck + "." };
      } else {
        s = { ok: false, why: "The mean shares the total out equally. One rent of " + money(highest) + " pulls it up to " + money(mean) + ", and " + below + " of the " + n + " renters pay less than that. Use the median." };
      }
    } else {
      if (state.summary === "mean") {
        s = { ok: true, why: "Total rent divided by the number of beds is exactly what the mean is: " + money(total) + " ÷ " + n + " = " + money(mean) + "." };
      } else if (same) {
        s = { ok: true, why: "For these " + n + " rents the median and the mean are both " + money(mean) + ", so the choice of summary makes no difference here. That is luck, not a rule" + luck + "." };
      } else {
        s = { ok: false, why: "The median ignores how large the top rent is. " + money(median) + " × " + n + " beds is " + money(median * n) + ", but these beds bring in " + money(total) + ". Use the mean." };
      }
    }
    s.name = "Summary";
    steps.push(s);

    steps.push(state.claim === "building"
      ? { name: "Claim", ok: true, why: "The claim stays with the building the data came from." }
      : { name: "Claim", ok: false, why: "The data come from one building. They cannot speak for the rest of West Campus." });

    var problems = 0;
    for (i = 0; i < steps.length; i++) if (!steps[i].ok) problems++;
    var overall = problems === 0
      ? "This claim holds up. Every step supports the next one."
      : "This claim has " + problems + (problems === 1 ? " weak step" : " weak steps") +
        ". The arithmetic is correct. The trouble is in the choices.";

    return { used: used, n: n, total: total, mean: mean, median: median, lowest: lowest,
             value: value, sentence: sentence, steps: steps, problems: problems, overall: overall };
  }

  // ---- the page ---------------------------------------------------------------------------------
  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "cb" + Math.floor(Math.random() * 1e6);
    // True on a phone-width page: the chart is then drawn narrower, with larger text.
    function narrow() { var w = root.clientWidth; return w > 0 && w < 480; }
    var state = {};
    for (var k in START) state[k] = START[k];

    // Printed copy: the widget is hidden and this note takes its place. tools/make_pdfs.py sets
    // window.__PAGE_URL__ just before printing; the setter below puts that address in the note.
    var note = el("div", { "class": "print-widget-note" });
    note.appendChild(el("strong", null, "This section has an interactive tool."));
    var noteText = el("span", null, " Open this chapter on the course reading site to use it.");
    note.appendChild(noteText);
    root.parentNode.insertBefore(note, root);
    try {
      var pageUrl;
      Object.defineProperty(window, "__PAGE_URL__", {
        configurable: true,
        get: function () { return pageUrl; },
        set: function (v) {
          pageUrl = v;
          if (v) {
            noteText.textContent = " Open it on the course reading site: ";
            var a = el("a", { "class": "print-url", href: v }, v);
            noteText.appendChild(a);
          }
        }
      });
    } catch (e) { /* the plain note stays */ }

    var controls = el("div", { "class": "cb-controls" });
    var radios = [];
    GROUPS.forEach(function (g) {
      var fs = el("fieldset", { "class": "cb-group" });
      fs.appendChild(el("legend", null, g.legend));
      g.options.forEach(function (o, i) {
        var id = uid + "-" + g.key + "-" + i;
        var wrap = el("div", { "class": "cb-option" });
        var input = el("input", { type: "radio", name: uid + "-" + g.key, id: id, value: o.value });
        if (state[g.key] === o.value) input.checked = true;
        input.addEventListener("change", function () {
          if (input.checked) { state[g.key] = o.value; update(true); }
        });
        radios.push({ group: g.key, input: input });
        wrap.appendChild(input);
        wrap.appendChild(el("label", { "for": id }, o.label));
        fs.appendChild(wrap);
      });
      controls.appendChild(fs);
    });
    var reset = el("button", { type: "button", "class": "btn btn-outline-secondary cb-reset" }, "Start over");
    reset.addEventListener("click", function () {
      for (var k in START) state[k] = START[k];
      radios.forEach(function (r) { r.input.checked = (state[r.group] === r.input.value); });
      update(true);
    });

    var W = 560, ROW = 22, TOP = 52, LEFT = 62, RIGHT = 480;
    var H = TOP + RENTS.length * ROW + 34;
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "class": "cb-svg" });
    var XMAX = 4000;
    function sx(v) { return LEFT + (v / XMAX) * (RIGHT - LEFT); }

    var claimBox = el("div", { "class": "cb-claim" });
    claimBox.appendChild(el("div", { "class": "cb-claim-label" }, "The claim you built"));
    var claimText = el("p", { "class": "cb-claim-text" });
    claimBox.appendChild(claimText);

    // The table's title is a paragraph above it, so it wraps on a phone, where the table scrolls sideways.
    // The caption itself stays for screen readers.
    var CAPTION = "How each step holds up (updates when you change a choice)";
    var tableTitle = el("p", { "class": "cb-table-title", "aria-hidden": "true" }, CAPTION);
    var table = el("table", { "class": "cb-table" });
    table.appendChild(el("caption", { "class": "cb-sr" }, CAPTION));
    var thead = el("thead"), hr = el("tr");
    ["Step", "Verdict", "Why"].forEach(function (h) { hr.appendChild(el("th", { scope: "col" }, h)); });
    thead.appendChild(hr); table.appendChild(thead);
    var tbody = el("tbody"); table.appendChild(tbody);

    var overall = el("p", { "class": "cb-overall" });
    var status = el("div", { "class": "cb-status", role: "status", "aria-live": "polite" });

    root.appendChild(controls);
    root.appendChild(reset);
    root.appendChild(svg);
    root.appendChild(claimBox);
    root.appendChild(tableTitle);
    root.appendChild(table);
    root.appendChild(overall);
    root.appendChild(status);

    function draw(r) {
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      var INK = "#1f2933", i, slim = narrow(), fs = slim ? 14 : 12, dy = slim ? 2 : 0;
      // Narrow layout: a narrower chart with taller rows, so the same words are larger on a phone.
      W = slim ? 360 : 560; RIGHT = slim ? 296 : 480; ROW = slim ? 24 : 22;
      H = TOP + RENTS.length * ROW + 34;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      svg.appendChild(svgEl("text", { x: LEFT, y: 16, "font-size": fs + 1, "font-weight": 700, fill: INK },
        "Monthly rent of each bed"));
      for (i = 0; i < RENTS.length; i++) {
        var inUse = state.data === "all" || AD[i];
        var y = TOP + i * ROW;
        svg.appendChild(svgEl("text", { x: LEFT - 8, y: y + 13 + dy, "text-anchor": "end", "font-size": fs, fill: INK }, "Bed " + (i + 1)));
        svg.appendChild(svgEl("rect", { x: LEFT, y: y + 2, width: sx(RENTS[i]) - LEFT, height: ROW - 7,
          fill: inUse ? "#1f6f8b" : "#ffffff", stroke: inUse ? "#1f6f8b" : "#5b6770",
          "stroke-width": 1.5, "stroke-dasharray": inUse ? "none" : "4 3" }));
        // the rent is written inside the bar, at its left end, so the summary line never crosses it
        svg.appendChild(svgEl("text", { x: LEFT + 6, y: y + 14 + dy, "font-size": fs, "font-weight": 700,
          fill: inUse ? "#ffffff" : INK }, money(RENTS[i])));
        if (!inUse) {
          svg.appendChild(svgEl("text", { x: sx(RENTS[i]) + 6, y: y + 14 + dy, "font-size": fs, fill: INK }, "not used"));
        }
      }
      var bottom = TOP + RENTS.length * ROW;
      svg.appendChild(svgEl("line", { x1: LEFT, x2: RIGHT, y1: bottom, y2: bottom, stroke: INK, "stroke-width": 1.5 }));
      for (var t = 0; t <= XMAX; t += 1000) {
        svg.appendChild(svgEl("line", { x1: sx(t), x2: sx(t), y1: bottom, y2: bottom + 5, stroke: INK, "stroke-width": 1 }));
        svg.appendChild(svgEl("text", { x: sx(t), y: bottom + 18, "text-anchor": "middle", "font-size": fs, fill: INK }, money(t)));
      }
      // the summary: a dashed line through the bars, labelled at the foot
      var vx = sx(r.value);
      svg.appendChild(svgEl("line", { x1: vx, x2: vx, y1: TOP - 6, y2: bottom, stroke: "#8a1c4f", "stroke-width": 2.5, "stroke-dasharray": "6 3" }));
      var name = state.summary === "mean" ? "Mean" : state.summary === "median" ? "Median" : "Lowest";
      svg.appendChild(svgEl("text", { x: vx - 4, y: TOP - 10, "text-anchor": "start", "font-size": fs + 1, "font-weight": 700, fill: "#8a1c4f" },
        name + " " + money(r.value)));
    }

    function update(announce) {
      var r = build(state);
      draw(r);
      claimText.textContent = "“" + r.sentence + "”";
      while (tbody.firstChild) tbody.removeChild(tbody.firstChild);
      r.steps.forEach(function (s) {
        var tr = el("tr");
        tr.appendChild(el("th", { scope: "row" }, s.name));
        var td = el("td");
        td.appendChild(el("span", { "class": "cb-badge " + (s.ok ? "cb-ok" : "cb-bad") }, s.ok ? "OK" : "Problem"));
        tr.appendChild(td);
        tr.appendChild(el("td", null, s.why));
        tbody.appendChild(tr);
      });
      overall.textContent = r.overall;
      overall.className = "cb-overall " + (r.problems ? "cb-overall-bad" : "cb-overall-ok");
      var name = state.summary === "mean" ? "mean" : state.summary === "median" ? "median" : "lowest rent";
      svg.setAttribute("aria-label", "Bar chart of nine monthly rents: " + RENTS.map(money).join(", ") +
        ". " + (r.n === RENTS.length ? "All nine are used." : "Only the three cheapest, the beds in the ad, are used.") + " The " + name + " of the rents in use is " + money(r.value) + ".");
      if (announce) {
        var bad = r.steps.filter(function (s) { return !s.ok; }).map(function (s) { return s.name; });
        status.textContent = "Claim: " + r.sentence + " " + r.overall +
          (bad.length ? " Weak: " + bad.join(", ") + "." : "");
      }
    }

    var wasNarrow = narrow();
    window.addEventListener("resize", function () {
      var now = narrow();
      if (now !== wasNarrow) { wasNarrow = now; update(false); }
    });
    update(false);
  }

  function ready() {
    var roots = document.querySelectorAll(".claim-builder");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (typeof window !== "undefined" && typeof document !== "undefined") {
    window.__claimBuilderBuild = build;   // for testing from the console
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
    else ready();
  }
})();
