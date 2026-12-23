// Sample picker: a made-up campus of 400 students, 120 of whom care a lot about football.
// 150 of them are at the tailgate, 105 of whom care a lot. Draw a sample two ways (a random
// draw from everyone, or a random draw from the tailgate crowd only) and
// compare the sample proportion with the population proportion. Vanilla JS, no dependencies,
// no network. Usage: <div class="sample-picker"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var COLS = 25, ROWS = 16, POP = COLS * ROWS;   // 400 made-up students
  var FANS = 120;                                // 30 percent care a lot (made up)
  var TG_FANS = 105, TG_OTHERS = 45;             // who is at the tailgate (made up): 150 students, 70 percent fans
  var MAX_HISTORY = 400;

  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // The campus: the same every time (fixed seed), fans scattered over the grid.
  function buildPopulation() {
    var rng = mulberry32(317), idx = [], i;
    for (i = 0; i < POP; i++) idx.push(i);
    for (i = POP - 1; i > 0; i--) {
      var j = Math.floor(rng() * (i + 1)), t = idx[i]; idx[i] = idx[j]; idx[j] = t;
    }
    var fan = [];
    for (i = 0; i < POP; i++) fan.push(false);
    for (i = 0; i < FANS; i++) fan[idx[i]] = true;
    return fan;
  }

  // The tailgate crowd: the same every time. TG_FANS of the fans and TG_OTHERS of the rest.
  function buildTailgate(fan) {
    var rng = mulberry32(2027), order = [], i, there = [], f = 0, o = 0;
    for (i = 0; i < fan.length; i++) order.push({ i: i, k: rng() });
    order.sort(function (a, b) { return a.k - b.k; });
    for (i = 0; i < order.length; i++) {
      var id = order[i].i;
      if (fan[id] && f < TG_FANS) { there.push(id); f++; }
      else if (!fan[id] && o < TG_OTHERS) { there.push(id); o++; }
    }
    return there;
  }

  // Draw n different students, each with the same chance, from a list of student numbers.
  // "Random draw" passes the whole campus; "Tailgate" passes only the tailgate crowd.
  function drawSample(pool, n, rng) {
    var a = pool.slice(), picked = [];
    for (var j = 0; j < n; j++) {
      var k = j + Math.floor(rng() * (a.length - j)), t = a[j]; a[j] = a[k]; a[k] = t;
      picked.push(a[j]);
    }
    return picked;
  }

  function countFans(fan, picked) {
    var x = 0;
    for (var i = 0; i < picked.length; i++) if (fan[picked[i]]) x++;
    return x;
  }

  function pct(x, n) { return Math.round(1000 * x / n) / 10; }       // one decimal
  function pctText(v) { return (Math.round(v * 10) / 10).toFixed(1).replace(/\.0$/, "") + " percent"; }

  var core = { buildPopulation: buildPopulation, buildTailgate: buildTailgate, TG_FANS: TG_FANS, TG_OTHERS: TG_OTHERS, drawSample: drawSample, countFans: countFans,
               pct: pct, pctText: pctText, POP: POP, FANS: FANS, mulberry32: mulberry32 };
  if (typeof document === "undefined") { globalThis.__samplePicker = core; return; }

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text) e.textContent = text;
    return e;
  }
  function svgEl(tag, attrs, text) {
    var e = document.createElementNS(SVGNS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text) e.textContent = text;
    return e;
  }

  var METHOD_LABEL = { random: "a random draw from the whole campus", tailgate: "a draw from the students at the tailgate only" };

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "sp" + Math.floor(Math.random() * 1e6);
    // True on a phone-width page: the charts are then drawn narrower, with larger marks and text.
    function narrow() { var w = root.clientWidth; return w > 0 && w < 480; }
    var fan = buildPopulation();
    var tailgate = buildTailgate(fan), everyone = [];
    for (var e = 0; e < POP; e++) everyone.push(e);
    var atTailgate = {};
    for (var g = 0; g < tailgate.length; g++) atTailgate[tailgate[g]] = true;
    var TRUE_PCT = pct(FANS, POP);
    // total counts every sample drawn; history keeps the most recent MAX_HISTORY of them for the chart.
    var state = { method: "random", n: 20, picked: null, x: 0, history: [], total: 0 };

    // Controls
    var controls = el("div", { "class": "sp-controls" });
    var fs = el("fieldset", { "class": "sp-field" });
    fs.appendChild(el("legend", null, "How the sample is chosen"));
    function radio(value, label, checked) {
      var wrap = el("label", { "class": "sp-radio", "for": uid + "-" + value });
      var inp = el("input", { type: "radio", name: uid + "-method", id: uid + "-" + value, value: value });
      if (checked) inp.checked = true;
      wrap.appendChild(inp);
      wrap.appendChild(document.createTextNode(" " + label));
      fs.appendChild(wrap);
      return inp;
    }
    var rRandom = radio("random", "Random draw: every student has the same chance", true);
    var rTail = radio("tailgate", "Tailgate: ask only students who are at the tailgate", false);
    var f2 = el("div", { "class": "sp-field" });
    var lab = el("label", { "for": uid + "-n" }, "Sample size (n): ");
    var nOut = el("span", { "class": "sp-val", "aria-hidden": "true" }, String(state.n));   // for the eye; the slider says its own value
    lab.appendChild(nOut);
    f2.appendChild(lab);
    var slider = el("input", { type: "range", id: uid + "-n", min: "10", max: "100", step: "10", value: String(state.n) });
    f2.appendChild(slider);
    controls.appendChild(fs); controls.appendChild(f2);

    var buttons = el("div", { "class": "sp-buttons" });
    var b1 = el("button", { type: "button", "class": "btn btn-primary" }, "Draw 1 sample");
    var b50 = el("button", { type: "button", "class": "btn btn-primary" }, "Draw 50 samples");
    var bClear = el("button", { type: "button", "class": "btn btn-outline-secondary" }, "Clear samples");
    buttons.appendChild(b1); buttons.appendChild(b50); buttons.appendChild(bClear);

    // Chart 1: the campus
    var t1 = el("p", { "class": "sp-title" }, "The whole campus: 400 students (the population)");
    var legend = el("p", { "class": "sp-legend" });
    legend.innerHTML =
      '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="8" cy="8" r="6" fill="#8a3d00"/></svg> cares a lot about football &nbsp; ' +
      '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="8" cy="8" r="5" fill="#ffffff" stroke="#5b6770" stroke-width="2"/></svg> does not &nbsp; ' +
      '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><rect x="1.5" y="1.5" width="13" height="13" fill="none" stroke="#1f2933" stroke-width="2"/></svg> in the sample &nbsp; ' +
      '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><circle cx="8" cy="8" r="6" fill="#8a3d00" opacity="0.3"/></svg> faded: not in this sample &nbsp; ' +
      '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><rect x="0.75" y="0.75" width="14.5" height="14.5" fill="#ffe2c6" stroke="#8a3d00" stroke-width="1.5"/></svg> at the tailgate: shaded, with a thin outline (shown when you choose Tailgate)';
    var GW = 520, GH = 340, STEP = 20, GX = 20, GY = 20;
    var grid = svgEl("svg", { viewBox: "0 0 " + GW + " " + GH, role: "img", "class": "sp-svg" });

    // Chart 2: every sample percent so far
    var t2 = el("p", { "class": "sp-title" }, "Each sample so far: the percent who care a lot (one dot per sample)");
    var SW = 520, SH = 170, SX0 = 30, SX1 = 490, AXIS = 130;
    var strip = svgEl("svg", { viewBox: "0 0 " + SW + " " + SH, role: "img", "class": "sp-svg" });
    function sx(p) { return SX0 + (p / 100) * (SX1 - SX0); }

    // Table
    var table = el("table", { "class": "sp-table" });
    table.appendChild(el("caption", null, "The population and your samples (updates after each draw)"));
    var tbody = el("tbody"); table.appendChild(tbody);
    var cells = {};
    function addRow(key, label) {
      var tr = el("tr");
      tr.appendChild(el("th", { scope: "row" }, label));
      cells[key] = el("td");
      tr.appendChild(cells[key]);
      tbody.appendChild(tr);
    }
    addRow("param", "Whole campus (the parameter)");
    addRow("stat", "Most recent sample (the statistic)");
    addRow("k", "Samples drawn so far");
    addRow("avg", "Average of the sample percents");
    addRow("lohi", "Lowest and highest sample percent");

    var desc = el("p", { "class": "sp-desc" });
    var status = el("div", { "class": "sp-status", role: "status", "aria-live": "polite" });

    root.appendChild(controls); root.appendChild(buttons);
    root.appendChild(t1); root.appendChild(legend); root.appendChild(grid);
    root.appendChild(t2); root.appendChild(strip);
    root.appendChild(table); root.appendChild(desc); root.appendChild(status);

    function drawGrid() {
      while (grid.firstChild) grid.removeChild(grid.firstChild);
      // 25 students to a row on a wide page, 16 on a phone, so the circles stay large enough to tell apart.
      var cols = narrow() ? 16 : COLS;
      GW = cols * STEP + 20; GH = (POP / cols) * STEP + 20;
      grid.setAttribute("viewBox", "0 0 " + GW + " " + GH);
      var inSample = {};
      if (state.picked) for (var p = 0; p < state.picked.length; p++) inSample[state.picked[p]] = true;
      for (var i = 0; i < POP; i++) {
        var cx = GX + (i % cols) * STEP, cy = GY + Math.floor(i / cols) * STEP;
        var dim = state.picked && !inSample[i];
        // The tint alone is too pale to see for some readers, so each tailgate cell also has an outline.
        if (state.method === "tailgate" && atTailgate[i]) grid.appendChild(svgEl("rect", { x: cx - 9.5, y: cy - 9.5, width: 19, height: 19, fill: "#ffe2c6", stroke: "#8a3d00", "stroke-width": 1, "class": "sp-tail" }));
        if (fan[i]) grid.appendChild(svgEl("circle", { cx: cx, cy: cy, r: 6, fill: "#8a3d00", opacity: dim ? 0.3 : 1 }));
        else grid.appendChild(svgEl("circle", { cx: cx, cy: cy, r: 5, fill: "#ffffff", stroke: "#5b6770", "stroke-width": 2, opacity: dim ? 0.3 : 1 }));
        if (inSample[i]) grid.appendChild(svgEl("rect", { x: cx - 9, y: cy - 9, width: 18, height: 18, fill: "none", stroke: "#1f2933", "stroke-width": 2 }));
      }
    }

    function drawStrip() {
      while (strip.firstChild) strip.removeChild(strip.firstChild);
      var slim = narrow(), fs = slim ? 15 : 13;
      SW = slim ? 360 : 520; SX1 = SW - 30; SH = slim ? 178 : 170;
      strip.setAttribute("viewBox", "0 0 " + SW + " " + SH);
      strip.appendChild(svgEl("line", { x1: SX0, x2: SX1, y1: AXIS, y2: AXIS, stroke: "#1f2933", "stroke-width": 2 }));
      for (var t = 0; t <= 100; t += 10) {
        strip.appendChild(svgEl("line", { x1: sx(t), x2: sx(t), y1: AXIS, y2: AXIS + 6, stroke: "#1f2933", "stroke-width": 1 }));
        if (slim && t % 20) continue;                 // on a narrow chart, a label at every other mark
        strip.appendChild(svgEl("text", { x: sx(t), y: AXIS + 20, "text-anchor": "middle", "font-size": fs, fill: "#1f2933" }, t + "%"));
      }
      strip.appendChild(svgEl("text", { x: (SX0 + SX1) / 2, y: SH - 4, "text-anchor": "middle", "font-size": fs, fill: "#1f2933" },
        "Percent of the sample who care a lot"));
      // true value
      var tx = sx(TRUE_PCT);
      strip.appendChild(svgEl("line", { x1: tx, x2: tx, y1: 24, y2: AXIS, stroke: "#1f2933", "stroke-width": 2, "stroke-dasharray": "5 3" }));
      strip.appendChild(svgEl("text", { x: tx, y: 16, "text-anchor": "middle", "font-size": fs, "font-weight": 700, fill: "#1f2933" },
        "Whole campus " + TRUE_PCT + "%"));
      // dots at their exact percent, stacked when equal
      var bins = {}, maxc = 0, i, b;
      for (i = 0; i < state.history.length; i++) {
        b = state.history[i];
        bins[b] = (bins[b] || 0) + 1;
        if (bins[b] > maxc) maxc = bins[b];
      }
      var dy = Math.min(8, (AXIS - 34) / Math.max(1, maxc));
      var r = Math.max(1.5, Math.min(3.5, dy / 2));
      var seen = {};
      for (i = 0; i < state.history.length; i++) {
        b = state.history[i];
        var k = seen[b] || 0; seen[b] = k + 1;
        var last = (i === state.history.length - 1);
        strip.appendChild(svgEl("circle", { cx: sx(b), cy: AXIS - 5 - k * dy, r: last ? r + 1.5 : r,
          fill: last ? "#8a1c4f" : "#1f6f8b", stroke: "#ffffff", "stroke-width": 0.75 }));
      }
    }

    function historyStats() {
      var h = state.history, s = 0, lo = Infinity, hi = -Infinity;
      for (var i = 0; i < h.length; i++) { s += h[i]; if (h[i] < lo) lo = h[i]; if (h[i] > hi) hi = h[i]; }
      return { k: h.length, avg: h.length ? s / h.length : null, lo: lo, hi: hi };
    }

    function render(message) {
      drawGrid(); drawStrip();
      var hs = historyStats();
      cells.param.textContent = FANS + " of " + POP + " care a lot: " + pctText(TRUE_PCT);
      cells.stat.textContent = state.picked
        ? state.x + " of " + state.n + " care a lot: " + pctText(pct(state.x, state.n))
        : "none yet";
      var capped = state.total > hs.k;                // more samples drawn than the chart keeps
      cells.k.textContent = capped ? state.total + " (the chart and the two rows below use the most recent " + hs.k + ")" : String(state.total);
      cells.avg.textContent = hs.k ? pctText(hs.avg) : "none yet";
      cells.lohi.textContent = hs.k ? pctText(hs.lo) + " and " + pctText(hs.hi) : "none yet";
      var text;
      if (!state.picked) {
        text = "No sample drawn yet. In the whole campus, " + FANS + " of " + POP + " students care a lot about football, which is " +
          pctText(TRUE_PCT) + ". " + (state.method === "tailgate" ? "At the tailgate are " + tailgate.length + " students, " + TG_FANS + " of whom care a lot. " : "") + "The sample will be " + state.n + " students chosen by " + METHOD_LABEL[state.method] + ".";
      } else {
        text = "The most recent sample is " + state.n + " students chosen by " + METHOD_LABEL[state.method] + ". " +
          state.x + " of them care a lot, which is " + pctText(pct(state.x, state.n)) + ". The whole campus is " + pctText(TRUE_PCT) + ". " +
          state.total + " sample" + (state.total === 1 ? "" : "s") + " so far" + (capped ? "; the most recent " + hs.k + " average " : ", averaging ") +
          pctText(hs.avg) + ", from " + pctText(hs.lo) + " to " + pctText(hs.hi) + ".";
      }
      desc.textContent = text;
      grid.setAttribute("aria-label", "Grid of 400 circles for 400 students. " + FANS +
        " filled circles care a lot about football and " + (POP - FANS) + " hollow circles do not. " +
        (state.method === "tailgate" ? "The " + tailgate.length + " students at the tailgate have a shaded, outlined background: " + TG_FANS + " filled and " + TG_OTHERS + " hollow. " : "") +
        (state.picked ? state.n + " students are boxed as the sample, and " + state.x + " of those are filled." : "No sample is marked yet."));
      strip.setAttribute("aria-label", "Number line from 0 to 100 percent with a dashed line at the campus value, " + TRUE_PCT + " percent. " +
        (hs.k ? hs.k + " dots, one per sample" + (capped ? " (the most recent " + hs.k + " of " + state.total + ")" : "") + ", average " + pctText(hs.avg) + ", lowest " + pctText(hs.lo) + ", highest " + pctText(hs.hi) + "."
              : "No samples yet."));
      status.textContent = message || "";
    }

    function draw(count) {
      for (var c = 0; c < count; c++) {
        state.picked = drawSample(state.method === "tailgate" ? tailgate : everyone, state.n, Math.random);
        state.x = countFans(fan, state.picked);
        state.history.push(pct(state.x, state.n));
        state.total++;
        if (state.history.length > MAX_HISTORY) state.history.shift();
      }
    }

    function clear() { state.picked = null; state.x = 0; state.history = []; state.total = 0; }

    function setMethod(m) {
      state.method = m; clear();
      render("Sample is now chosen by " + METHOD_LABEL[m] + ". Samples cleared.");
    }
    rRandom.addEventListener("change", function () { if (rRandom.checked) setMethod("random"); });
    rTail.addEventListener("change", function () { if (rTail.checked) setMethod("tailgate"); });
    slider.addEventListener("input", function () {
      state.n = parseInt(slider.value, 10);
      nOut.textContent = String(state.n);
    });
    slider.addEventListener("change", function () {
      state.n = parseInt(slider.value, 10);
      clear();
      render("Sample size set to " + state.n + ". Samples cleared.");
    });
    b1.addEventListener("click", function () { draw(1); render("Drew 1 sample. " ); status.textContent = desc.textContent; });
    b50.addEventListener("click", function () { draw(50); render(""); status.textContent = "Drew 50 samples. " + desc.textContent; });
    bClear.addEventListener("click", function () { clear(); render("Samples cleared."); });

    var wasNarrow = narrow();
    window.addEventListener("resize", function () {
      var now = narrow();
      if (now !== wasNarrow) { wasNarrow = now; render(status.textContent); }
    });
    render("");
  }

  function ready() {
    var roots = document.querySelectorAll(".sample-picker");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
