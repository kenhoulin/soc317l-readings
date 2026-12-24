// Sample picker: a campus of 400 students, 120 of whom care a lot about football.
// 150 of them are at the tailgate, 105 of whom care a lot; they are always drawn as a block on the
// right of the campus. Draw samples of 60 two ways (from everyone, or from the tailgate block only) and
// compare the sample percents, and the mean of each kind, with the campus percent. Samples of both kinds
// build up on one chart, up to MAX_DRAWS in all. Vanilla JS, no dependencies, no network.
// Usage: <div class="sample-picker"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var POP = 400, FANS = 120;                     // 30 percent care a lot
  var TG = 150, TG_FANS = 105;                   // who is at the tailgate: 70 percent fans
  var N = 60;                                    // the size of every sample
  var DRAW_MS = 3000;                            // how long a draw takes to show, one student at a time
  var MAX_DRAWS = 10;                            // the most samples on the chart, of both kinds together
  var REST = POP - TG;                           // students 0 to 249 are elsewhere, 250 to 399 at the tailgate

  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function range(from, to) { var a = []; for (var i = from; i < to; i++) a.push(i); return a; }

  // Draw n different students, each with the same chance, from a list of student numbers.
  function drawSample(pool, n, rng) {
    var a = pool.slice(), picked = [];
    for (var j = 0; j < n; j++) {
      var k = j + Math.floor(rng() * (a.length - j)), t = a[j]; a[j] = a[k]; a[k] = t;
      picked.push(a[j]);
    }
    return picked;
  }

  // Who cares a lot: the same every time (fixed seed), scattered within each of the two groups.
  function buildPopulation() {
    var rng = mulberry32(317), fan = [];
    for (var i = 0; i < POP; i++) fan.push(false);
    drawSample(range(0, REST), FANS - TG_FANS, rng).concat(drawSample(range(REST, POP), TG_FANS, rng))
      .forEach(function (id) { fan[id] = true; });
    return fan;
  }

  function countFans(fan, picked) {
    var x = 0;
    for (var i = 0; i < picked.length; i++) if (fan[picked[i]]) x++;
    return x;
  }

  function pct(x, n) { return Math.round(1000 * x / n) / 10; }       // one decimal
  function pctText(v) { return (Math.round(v * 10) / 10).toFixed(1).replace(/\.0$/, "") + " percent"; }

  function pctShort(v) { return (Math.round(v * 10) / 10) + "%"; }

  // For each kind: how many samples (k), and the mean, lowest, and highest of their percents.
  function summarize(history) {
    var out = {};
    ["random", "tailgate"].forEach(function (kind) {
      var p = history.filter(function (h) { return h.kind === kind; }).map(function (h) { return 100 * h.x / N; });
      out[kind] = { k: p.length, mean: p.reduce(function (a, b) { return a + b; }, 0) / (p.length || 1),
        lo: Math.min.apply(null, p), hi: Math.max.apply(null, p) };
    });
    return out;
  }

  if (typeof document === "undefined") {
    globalThis.__samplePicker = { buildPopulation: buildPopulation, drawSample: drawSample, countFans: countFans, range: range,
      pct: pct, pctText: pctText, mulberry32: mulberry32, POP: POP, FANS: FANS, REST: REST, TG: TG, TG_FANS: TG_FANS, N: N,
      summarize: summarize, pctShort: pctShort, MAX_DRAWS: MAX_DRAWS };
    return;
  }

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

  // The two ways to choose a sample. Each has its own color and its own mark on the chart, so color is never the only cue.
  var KINDS = {
    random: { name: "Random draw", mark: "a circle", color: "#1f6f8b", by: "a random draw from the whole campus" },
    tailgate: { name: "Tailgate", mark: "a diamond", color: "#8a3d00", by: "a draw from the students at the tailgate only" }
  };

  // One sample on the chart: a circle for a random draw, a diamond for the tailgate. The most recent one is larger, with a dark edge.
  function sampleMark(kind, x, y, r, recent) {
    var look = { fill: KINDS[kind].color, stroke: recent ? "#1f2933" : "#ffffff", "stroke-width": recent ? 1.75 : 0.75 };
    if (recent) r += 1.5;
    if (kind === "random") { look.cx = x; look.cy = y; look.r = r; return svgEl("circle", look); }
    r *= 1.25;
    look.d = "M" + x + " " + (y - r) + "l" + r + " " + r + "l" + -r + " " + r + "l" + -r + " " + -r + "z";
    return svgEl("path", look);
  }

  // The mean of all samples of one kind: a triangle that points up at the axis.
  function meanMark(color, x, y) {
    return svgEl("path", { d: "M" + x + " " + y + "l8 13h-16z", fill: color, stroke: "#1f2933", "stroke-width": 1 });
  }

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "sp" + Math.floor(Math.random() * 1e6);
    // True on a phone-width page: the charts are then drawn narrower, with larger marks and text.
    function narrow() { var w = root.clientWidth; return w > 0 && w < 480; }
    var fan = buildPopulation();
    var POOL = { random: range(0, POP), tailgate: range(REST, POP) };
    var TRUE_PCT = pct(FANS, POP);
    // picked: the students boxed so far, x: how many of them care a lot, history: every finished sample ({ kind, x }), of
    // both kinds, drawing: the draw being shown (its kind, sample, start time, and timer), or null.
    var state = { kind: "random", picked: null, x: 0, history: [], drawing: null };

    // Controls
    var controls = el("div", { "class": "sp-controls" });
    var fs = el("fieldset", { "class": "sp-field" });
    fs.appendChild(el("legend", null, "How the next sample of " + N + " is chosen"));
    function radio(kind, label) {
      var wrap = el("label", { "class": "sp-radio", "for": uid + "-" + kind });
      var inp = el("input", { type: "radio", name: uid + "-kind", id: uid + "-" + kind, value: kind });
      inp.checked = kind === state.kind;
      // Changing the method keeps every sample so far. A draw still being shown is finished first, as the kind it began as.
      inp.addEventListener("change", function () {
        if (!inp.checked) return;
        if (state.drawing) finish();
        state.kind = kind;
        status.textContent = "The next sample will be chosen by " + KINDS[kind].by + ". Your samples stay on the chart.";
      });
      wrap.appendChild(inp);
      wrap.appendChild(document.createTextNode(" " + label));
      fs.appendChild(wrap);
    }
    radio("random", "Random draw: from the whole campus");
    radio("tailgate", "Tailgate: from the shaded block only");
    controls.appendChild(fs);

    var buttons = el("div", { "class": "sp-buttons" });
    var bDraw = el("button", { type: "button", "class": "btn btn-primary" }, "Draw another sample");
    var bClear = el("button", { type: "button", "class": "btn btn-outline-secondary" }, "Clear all samples");
    buttons.appendChild(bDraw); buttons.appendChild(bClear);

    // One entry of a key: a small picture, then words.
    function icon(node) {
      var s = svgEl("svg", { viewBox: "0 0 16 16", width: 16, height: 16, "aria-hidden": "true", "class": "sp-key" });
      s.appendChild(node);
      return s;
    }
    function key(parent, node, words) {
      var span = parent.appendChild(el("span"));
      span.appendChild(icon(node));
      span.appendChild(document.createTextNode(" " + words));
    }

    // Chart 1: the campus
    var t1 = el("p", { "class": "sp-title" }, "The population: all 400 students on campus");
    var key1 = el("p", { "class": "sp-legend" });
    key(key1, svgEl("circle", { cx: 8, cy: 8, r: 6, fill: "#8a3d00" }), "cares a lot about football");
    key(key1, svgEl("circle", { cx: 8, cy: 8, r: 5, fill: "#ffffff", stroke: "#5b6770", "stroke-width": 2 }), "does not");
    key(key1, svgEl("rect", { x: 1.5, y: 1.5, width: 13, height: 13, fill: "none", stroke: "#1f2933", "stroke-width": 2 }), "in the most recent sample");
    var grid = svgEl("svg", { role: "img", "class": "sp-svg" });
    var recent = el("p", { "class": "sp-recent" });

    // Chart 2: every sample percent so far
    var t2 = el("p", { "class": "sp-title" });
    var key2 = el("p", { "class": "sp-legend" });
    key(key2, sampleMark("random", 8, 8, 5), "a random sample");
    key(key2, sampleMark("tailgate", 8, 8, 5), "a tailgate sample");
    key(key2, meanMark("#ffffff", 8, 2), "the mean of all samples of that color");
    var strip = svgEl("svg", { role: "img", "class": "sp-svg" });

    // Table: one row for each kind. The class ss-table keeps the site's phone rule (scroll sideways) off it, so it must fit.
    var table = el("table", { "class": "sp-table ss-table", "aria-label": "Your samples so far, by how they were chosen" });
    var headRow = table.appendChild(el("thead")).appendChild(el("tr"));
    ["Samples", "Count", "Mean", "Low", "High"].forEach(function (h) { headRow.appendChild(el("th", { scope: "col" }, h)); });
    var tbody = table.appendChild(el("tbody")), cells = {};
    ["random", "tailgate"].forEach(function (kind) {
      var tr = tbody.appendChild(el("tr")), th = tr.appendChild(el("th", { scope: "row" }));
      th.appendChild(icon(sampleMark(kind, 8, 8, 5)));
      th.appendChild(document.createTextNode(" " + KINDS[kind].name));
      cells[kind] = [0, 1, 2, 3].map(function () { return tr.appendChild(el("td")); });
    });

    var status = el("div", { "class": "sp-status", role: "status" });   // read out by screen readers, not shown

    [controls, buttons, t1, key1, grid, recent, t2, key2, strip, table, status].forEach(function (part) { root.appendChild(part); });

    // Two blocks side by side: everyone else on the left, the tailgate crowd (shaded) on the right.
    var marks = [], cell = 12;                                    // each student's circle and place, and the size of a box
    function drawGrid() {
      while (grid.firstChild) grid.removeChild(grid.firstChild);
      var slim = narrow(), rows = slim ? 20 : 10, step = slim ? 14 : 12, r = slim ? 4.6 : 4, fs = slim ? 15 : 13;
      var colsL = Math.ceil(REST / rows), colsR = Math.ceil(TG / rows);
      var pad = 10, gap = 20, top = 28;
      var xR = pad + colsL * step + gap, W = xR + colsR * step + pad, H = top + rows * step + pad;
      grid.setAttribute("viewBox", "0 0 " + W + " " + H);
      grid.appendChild(svgEl("rect", { x: xR - 6, y: 3, width: colsR * step + 12, height: H - 6, rx: 4, fill: "#ffe9d4", stroke: "#8a3d00", "stroke-width": 1.5 }));
      grid.appendChild(svgEl("text", { x: pad, y: 19, "font-size": fs, "font-weight": 700, fill: "#1f2933" }, "Not at the tailgate: " + REST));
      grid.appendChild(svgEl("text", { x: xR, y: 19, "font-size": fs, "font-weight": 700, fill: "#1f2933" }, (slim ? "Tailgate: " : "At the tailgate: ") + TG));
      cell = step; marks = [];
      for (var i = 0; i < POP; i++) {
        var k = i < REST ? i : i - REST, col = Math.floor(k / rows);     // filled column by column, outward from the middle
        var cx = (i < REST ? pad + (colsL - 1 - col) * step : xR + col * step) + step / 2;
        var cy = top + (k % rows) * step + step / 2;
        var dot = fan[i] ? svgEl("circle", { cx: cx, cy: cy, r: r, fill: "#8a3d00" })
          : svgEl("circle", { cx: cx, cy: cy, r: r - 0.7, fill: "#ffffff", stroke: "#5b6770", "stroke-width": 1.4 });
        if (state.picked) dot.setAttribute("opacity", 0.35);             // everyone fades when a draw starts
        marks.push({ dot: grid.appendChild(dot), cx: cx, cy: cy });
      }
      (state.picked || []).forEach(box);
    }

    // Mark one student as picked: full color, with a box around the circle.
    function box(id) {
      var m = marks[id];
      m.dot.setAttribute("opacity", 1);
      grid.appendChild(svgEl("rect", { x: m.cx - cell / 2 + 0.7, y: m.cy - cell / 2 + 0.7, width: cell - 1.4, height: cell - 1.4, fill: "none", stroke: "#1f2933", "stroke-width": 1.4 }));
    }

    function drawStrip(sums) {
      while (strip.firstChild) strip.removeChild(strip.firstChild);
      var slim = narrow(), fs = slim ? 15 : 13, axis = 100;
      var W = slim ? 360 : 520, H = axis + (slim ? 62 : 58), x0 = 30, x1 = W - 30;
      function sx(p) { return x0 + (p / 100) * (x1 - x0); }
      strip.setAttribute("viewBox", "0 0 " + W + " " + H);
      strip.appendChild(svgEl("line", { x1: x0, x2: x1, y1: axis, y2: axis, stroke: "#1f2933", "stroke-width": 2 }));
      for (var t = 0; t <= 100; t += slim ? 20 : 10) {
        strip.appendChild(svgEl("line", { x1: sx(t), x2: sx(t), y1: axis, y2: axis + 4, stroke: "#1f2933", "stroke-width": 1 }));
        strip.appendChild(svgEl("text", { x: sx(t), y: axis + 33, "text-anchor": "middle", "font-size": fs, fill: "#1f2933" }, t + "%"));
      }
      strip.appendChild(svgEl("text", { x: W / 2, y: H - 6, "text-anchor": "middle", "font-size": fs, fill: "#1f2933" },
        "Percent of the sample who care a lot"));
      // the campus value
      var tx = sx(TRUE_PCT);
      strip.appendChild(svgEl("line", { x1: tx, x2: tx, y1: 24, y2: axis, stroke: "#1f2933", "stroke-width": 2, "stroke-dasharray": "5 3" }));
      strip.appendChild(svgEl("text", { x: tx, y: 16, "text-anchor": "middle", "font-size": fs, "font-weight": 700, fill: "#1f2933" },
        "Whole campus (parameter): " + TRUE_PCT + "%"));
      // one mark per sample at its exact percent, stacked when equal
      var count = {}, tallest = 1, seen = {};
      state.history.forEach(function (h) { count[h.x] = (count[h.x] || 0) + 1; tallest = Math.max(tallest, count[h.x]); });
      var dy = Math.min(10, (axis - 36) / tallest);
      state.history.forEach(function (h, i) {
        var k = seen[h.x] || 0; seen[h.x] = k + 1;
        strip.appendChild(sampleMark(h.kind, sx(100 * h.x / N), axis - 7 - k * dy, 4, i === state.history.length - 1));
      });
      // the mean of each kind: a triangle under the axis, with its value on the outer side (or the inner side, if there is no room)
      ["random", "tailgate"].forEach(function (kind) {
        var s = sums[kind];
        if (!s.k) return;
        var x = sx(s.mean), words = (slim ? "" : "mean ") + pctShort(s.mean), left = kind === "random" && x > (slim ? 65 : 100);
        strip.appendChild(meanMark(KINDS[kind].color, x, axis + 3));
        strip.appendChild(svgEl("text", { x: x + (left ? -11 : 11), y: axis + 16, "text-anchor": left ? "end" : "start", "font-size": fs, "font-weight": 700,
          fill: KINDS[kind].color, stroke: "#ffffff", "stroke-width": 3, "stroke-linejoin": "round", "paint-order": "stroke" }, words));
      });
    }

    function recentText() {
      if (state.drawing) return "Drawing (" + KINDS[state.drawing.kind].name.toLowerCase() + "): " + state.x + " of " + state.picked.length + " so far care a lot";
      if (!state.picked) return "No sample drawn yet.";
      return "Most recent sample (" + KINDS[state.history[state.history.length - 1].kind].name.toLowerCase() + "): " +
        state.x + " of " + N + " care a lot, or " + pctText(pct(state.x, N));
    }

    // message: said to screen readers after a change.
    function render(message) {
      var sums = summarize(state.history), used = state.history.length, full = used >= MAX_DRAWS;
      drawGrid(); drawStrip(sums);
      t2.textContent = "Your samples: " + used + " of " + MAX_DRAWS + (full ? ". Clear them to draw more." : "");
      recent.textContent = recentText();
      ["random", "tailgate"].forEach(function (kind) {
        var s = sums[kind];
        [String(s.k), s.k ? pctShort(s.mean) : "\u2013", s.k ? pctShort(s.lo) : "\u2013", s.k ? pctShort(s.hi) : "\u2013"]
          .forEach(function (v, i) { cells[kind][i].textContent = v; });
      });
      // At the limit the button is off but can still hold keyboard focus, so nobody loses their place.
      bDraw.classList.toggle("disabled", full);
      if (full) bDraw.setAttribute("aria-disabled", "true"); else bDraw.removeAttribute("aria-disabled");
      grid.setAttribute("aria-label", "One circle for each of 400 students; " + FANS + " filled circles care a lot about football. " +
        "Left: " + REST + " students who are not at the tailgate, " + (FANS - TG_FANS) + " of them filled. " +
        "Right, in a shaded block: " + TG + " students at the tailgate, " + TG_FANS + " of them filled. " +
        (state.drawing ? "A sample is being drawn." : state.picked ? N + " students are boxed as the most recent sample, and " + state.x + " of those are filled." : "No sample is marked yet."));
      strip.setAttribute("aria-label", "Number line from 0 to 100 percent with a dashed line at the campus value, " + TRUE_PCT + " percent. " +
        (used ? ["random", "tailgate"].filter(function (kind) { return sums[kind].k; }).map(function (kind) {
          var s = sums[kind];
          return KINDS[kind].name + ": " + s.k + (s.k === 1 ? " sample" : " samples") + ", each marked by " + KINDS[kind].mark + ", from " + pctText(s.lo) + " to " + pctText(s.hi) +
            ", with a triangle at their mean, " + pctText(s.mean) + ".";
        }).join(" ") : "No samples yet."));
      status.textContent = message || "";
    }

    // A draw is shown over DRAW_MS: the students are boxed one at a time, in the order they were picked, and then
    // its mark appears. Pressing the button again skips to the result. The clock, not the number of steps, sets the
    // pace, so a slow computer still finishes on time. With "reduce motion" on, the result shows at once.
    function draw() {
      if (state.drawing) {
        if (Date.now() - state.drawing.start > 400) finish();           // the second half of a double-click does not skip
        return;
      }
      if (state.history.length >= MAX_DRAWS) return;
      state.drawing = { kind: state.kind, sample: drawSample(POOL[state.kind], N, Math.random), start: Date.now(), timer: null };
      if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) { finish(); return; }
      state.picked = []; state.x = 0;
      bDraw.style.minWidth = bDraw.offsetWidth + "px";                   // the button keeps its width when its words change
      bDraw.textContent = "Skip to the result";
      render("Drawing " + N + " students.");
      state.drawing.timer = setInterval(step, DRAW_MS / N);
    }

    function step() {
      var d = state.drawing, due = Math.min(N, Math.floor(N * (Date.now() - d.start) / DRAW_MS));
      while (state.picked.length < due) {
        var id = d.sample[state.picked.length];
        state.picked.push(id);
        if (fan[id]) state.x++;
        box(id);
      }
      recent.textContent = recentText();
      if (due === N) finish();
    }

    // Ends the draw being shown, if there is one, and gives the button its words back.
    function stop() {
      if (!state.drawing) return;
      clearInterval(state.drawing.timer);
      state.drawing = null;
      bDraw.textContent = "Draw another sample";
    }

    function finish() {
      var kind = state.drawing.kind;
      state.picked = state.drawing.sample;
      state.x = countFans(fan, state.picked);
      state.history.push({ kind: kind, x: state.x });
      stop();
      render();
      var s = summarize(state.history)[kind];
      status.textContent = "Drew a sample of " + N + " students by " + KINDS[kind].by + ": " + state.x + " care a lot, or " + pctText(pct(state.x, N)) +
        ". " + s.k + " of this kind so far, with a mean of " + pctText(s.mean) + ". " + state.history.length + " of " + MAX_DRAWS + " draws used" +
        (state.history.length >= MAX_DRAWS ? ". Clear all samples to draw more." : ".");
    }

    bDraw.addEventListener("click", draw);
    bClear.addEventListener("click", function () {
      stop();
      state.picked = null; state.x = 0; state.history = [];
      render("All samples cleared.");
    });

    var wasNarrow = narrow();
    window.addEventListener("resize", function () {
      var now = narrow();
      if (now !== wasNarrow) { wasNarrow = now; render(); }
    });
    render();
  }

  function ready() {
    var roots = document.querySelectorAll(".sample-picker");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
