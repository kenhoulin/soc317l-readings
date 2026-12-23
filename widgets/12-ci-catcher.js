// Confidence-interval coverage simulator. Vanilla JS, no dependencies, no network, nothing stored.
// Usage: <div class="ci-catcher"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var count = 0;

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

  function add(svg, tag, attrs, text) { return svg.appendChild(svgEl(tag, attrs, text)); }

  function line(svg, x1, y1, x2, y2, color, width, dash) {
    var a = { x1: x1, y1: y1, x2: x2, y2: y2, stroke: color, "stroke-width": width };
    if (dash) a["stroke-dasharray"] = dash;
    return add(svg, "line", a);
  }

  function label(svg, x, y, text, anchor, size, color, weight) {
    return add(svg, "text", { x: x, y: y, "text-anchor": anchor || "middle", "font-size": size || 15,
      fill: color || "#1f2933", "font-weight": weight || 400 }, text);
  }

  function field(box, id, text) {
    var f = el("div", { "class": "ci-field" });
    var lab = el("label", { "for": id }, text);
    f.appendChild(lab);
    box.appendChild(f);
    return { wrap: f, label: lab };
  }

  function select(box, id, text, options, value) {
    var f = field(box, id, text);
    var s = el("select", { id: id });
    options.forEach(function (o) { s.appendChild(el("option", { value: o[0] }, o[1])); });
    s.value = value;
    f.wrap.appendChild(s);
    return { input: s, wrap: f.wrap, start: value };
  }

  function makeTable(caption, rows) {
    var table = el("table", { "class": "ci-table" });
    table.appendChild(el("caption", null, caption));
    var body = el("tbody"), cells = {};
    rows.forEach(function (r) {
      var tr = el("tr");
      tr.appendChild(el("th", { scope: "row" }, r[1]));
      cells[r[0]] = tr.appendChild(el("td"));
      body.appendChild(tr);
    });
    table.appendChild(body);
    return { table: table, cells: cells };
  }

  function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }

  var MU = 25, SIGMA = 6, XMIN = 20, XMAX = 30, SHOWN = 50;
  var Z = { "90": 1.645, "95": 1.96, "99": 2.576 };

  function normal() {
    var u = 1 - Math.random(), v = Math.random();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  }

  function drawSample(n) {
    var mean = 0, ss = 0;
    for (var i = 1; i <= n; i++) {          // Welford's running mean and sum of squares
      var x = MU + SIGMA * normal(), d = x - mean;
      mean += d / i; ss += d * (x - mean);
    }
    return { m: mean, s: Math.sqrt(ss / (n - 1)) };
  }

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "ci" + (++count) + "-" + Math.floor(Math.random() * 1e6);
    var W = 540, H = 478, X0 = 24, X1 = 516, TOP = 36, ROW = 7.8, BASE = TOP + SHOWN * ROW + 4;
    function sx(v) { return X0 + (Math.max(XMIN, Math.min(XMAX, v)) - XMIN) / (XMAX - XMIN) * (X1 - X0); }
    var samples = [];

    var intro = el("p", { "class": "ci-intro" }, "Population: minutes it takes students to get to campus, normal, true mean 25, SD 6.");
    var controls = el("div", { "class": "ci-controls" });
    var level = select(controls, uid + "-c", "Confidence level", [["90", "90%"], ["95", "95%"], ["99", "99%"]], "95");
    var size = select(controls, uid + "-n", "Sample size (n)", [["25", "25"], ["100", "100"], ["400", "400"]], "100");
    var buttons = el("div", { "class": "ci-buttons" });
    function button(text, kind, fn) {
      var b = el("button", { type: "button", "class": "btn " + kind }, text);
      b.addEventListener("click", function () { touched = true; fn(); });
      buttons.appendChild(b);
    }
    button("Draw 1 sample", "btn-primary", function () { draw(1); });
    button("Draw 20 samples", "btn-primary", function () { draw(20); });
    button("Draw 100 samples", "btn-primary", function () { draw(100); });
    button("Reset", "btn-outline-secondary", function () {
      level.input.value = level.start; size.input.value = size.start; samples = []; update();
    });
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "class": "ci-svg" });
    var key = el("p", { "class": "ci-key" },
      "Solid blue line, round dot: the interval contains 25. Thick dashed orange line, x: it misses 25. An arrowhead: the interval runs past the end of the axis. The chart shows the last 50, newest at the bottom.");
    var t = makeTable("Results", [["k", "Intervals drawn"], ["hit", "Number that contain 25"], ["pct", "Percent that contain 25"],
      ["width", "Average width (minutes)"], ["last", "Most recent interval (low, high)"]]);
    // Shown for samples under 30 (as in the Z test explorer): z* with a sample SD is then a little too small.
    var small = el("p", { "class": "ci-note" },
      "With a small sample and an unknown population SD, z* is slightly too small, so a few more intervals miss than the level says. A t multiplier (chapter 13) corrects this.");
    var desc = el("p", { "class": "ci-desc" });
    // Announcements for screen readers: the sentence, once the reader's changes pause. Not shown.
    var status = el("div", { "class": "ci-status", role: "status" });
    var touched = false, timer = null;
    function say(text) {
      desc.textContent = text;
      if (!touched) return;
      clearTimeout(timer);
      timer = setTimeout(function () { status.textContent = text; }, 400);
    }
    function changed() { touched = true; update(); }
    // True on a phone-width page: the chart is then drawn narrower, so its text stays readable.
    function narrow() { var w = root.clientWidth; return w > 0 && w < 480; }
    [intro, controls, buttons, svg, key, t.table, small, desc, status].forEach(function (n) { root.appendChild(n); });

    function interval(sm) {
      var half = Z[level.input.value] * sm.s / Math.sqrt(+size.input.value);
      return { m: sm.m, lo: sm.m - half, hi: sm.m + half };
    }

    function draw(k) {
      for (var i = 0; i < k; i++) samples.push(drawSample(+size.input.value));
      update();
    }

    function update() {
      var hits = 0, width = 0, total = samples.length, last = null;
      for (var i = 0; i < total; i++) {
        last = interval(samples[i]);
        if (last.lo <= MU && MU <= last.hi) hits++;
        width += last.hi - last.lo;
      }
      var pct = total ? (100 * hits / total).toFixed(1) + "%" : "none yet";
      var lastText = last ? "(" + last.lo.toFixed(3) + ", " + last.hi.toFixed(3) + ")" : "none yet";
      t.cells.k.textContent = String(total);
      t.cells.hit.textContent = String(hits);
      t.cells.pct.textContent = pct;
      t.cells.width.textContent = total ? (width / total).toFixed(3) : "none yet";
      t.cells.last.textContent = lastText;
      var lv = level.input.value + "%";
      small.hidden = +size.input.value >= 30;
      say(total
        ? "At " + lv + " confidence, " + hits + " of your " + total + " interval" + (total === 1 ? "" : "s") + " (" + pct + ") " +
          (hits === 1 ? "contains" : "contain") + " the true mean of 25."
        : "You have not drawn any samples yet.");

      // On a phone the chart is drawn narrower, so the same text is larger on the screen.
      W = narrow() ? 360 : 540; X1 = W - 24;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      clear(svg);
      add(svg, "rect", { x: 0, y: 0, width: W, height: H, fill: "#ffffff" });
      line(svg, sx(MU), TOP - 8, sx(MU), BASE, "#1f2933", 1.5);
      label(svg, sx(MU), 20, "True mean: 25", "middle", 16, "#1f2933", 700);
      line(svg, X0, BASE, X1, BASE, "#1f2933", 1.5);
      [20, 22.5, 25, 27.5, 30].forEach(function (v) {
        line(svg, sx(v), BASE, sx(v), BASE + 5, "#1f2933", 1);
        label(svg, sx(v), BASE + 21, String(v));
      });
      label(svg, W / 2, BASE + 40, "Minutes to campus");
      if (!total) {
        add(svg, "rect", { x: W / 2 - 140, y: 190, width: 280, height: 56, fill: "#ffffff", stroke: "#5b6770" });
        label(svg, W / 2, 214, "No samples yet.");
        label(svg, W / 2, 235, "Press Draw 1 sample.");
      }
      var first = Math.max(0, total - SHOWN);
      for (var j = first; j < total; j++) {
        var iv = interval(samples[j]), y = TOP + (j - first) * ROW + ROW / 2;
        var hit = iv.lo <= MU && MU <= iv.hi, color = hit ? "#1f6f8b" : "#8a3d00";
        var g = add(svg, "g", { "class": hit ? "ci-hit" : "ci-miss" });
        line(g, sx(iv.lo), y, sx(iv.hi), y, color, hit ? 2 : 3.5, hit ? null : "7 3");
        if (iv.lo < XMIN) add(g, "polygon", { points: (X0 - 8) + "," + y + " " + X0 + "," + (y - 4) + " " + X0 + "," + (y + 4), fill: color });
        if (iv.hi > XMAX) add(g, "polygon", { points: (X1 + 8) + "," + y + " " + X1 + "," + (y - 4) + " " + X1 + "," + (y + 4), fill: color });
        var x = sx(iv.m);
        if (hit) add(g, "circle", { cx: x, cy: y, r: 3.4, fill: color });
        else {
          line(g, x - 4.5, y - 4.5, x + 4.5, y + 4.5, color, 2.5);
          line(g, x - 4.5, y + 4.5, x + 4.5, y - 4.5, color, 2.5);
        }
      }
      svg.setAttribute("aria-label", "Confidence intervals on an axis from 20 to 30 minutes, with a line at the true mean, 25. " +
        (total ? total + " intervals drawn, " + hits + " contain 25 (" + pct + "). Most recent " + lastText + ". Arrowheads mark intervals that run past the axis."
               : "No intervals drawn yet."));
    }

    level.input.addEventListener("change", changed);
    size.input.addEventListener("change", function () { samples = []; changed(); });
    var wasNarrow = narrow();
    window.addEventListener("resize", function () {
      var now = narrow();
      if (now !== wasNarrow) { wasNarrow = now; update(); }
    });
    update();
  }

  function ready() {
    var roots = document.querySelectorAll(".ci-catcher");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
