// Sampling-distribution simulator. Vanilla JS, no dependencies, no network.
// Usage: <div class="sampling-sim"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var POP_SIZE = 100000;
  var BINS = 40;
  var LO = 0, HI = 100;             // all three charts run from 0 to 100; the few values beyond go at the ends

  // Each new sample takes the next color. Neighbors in this order, last to first included, stay distinct for
  // color-blind readers, and all of them stand out from the gray bars.
  var COLORS = ["#e0561a", "#6a4ce2", "#1a9e4b", "#b5179e"], GRAY = "#8593a0", INK = "#1f2933";

  // How long a draw takes, in seconds: 5 for one sample and 10 for 100 samples when n = 10, growing with log(n).
  function seconds(count, n) { return (count === 1 ? 5 : 10) * (1 + Math.log(n) / Math.LN10) / 2; }

  // One sample's timeline, as shares of its time: the values fall in, the mean appears, the mean drops to the bottom chart.
  var DOTS = 0.62, FALL = 0.06, MEAN = 0.7, DROP = 0.82, LAND = 0.92;

  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function normal(rng) {
    var u = 1 - rng(), v = rng();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  }

  var SHAPES = {
    normal: { label: "Normal (bell-shaped)", draw: function (r) { return 50 + 15 * normal(r); } },
    skewed: { label: "Right-skewed", draw: function (r) { var v; do { v = -20 * Math.log(1 - r()); } while (v > 100); return v; } },
    uniform: { label: "Uniform (flat)", draw: function (r) { return 100 * r(); } },
    bimodal: { label: "Two humps", draw: function (r) { return (r() < 0.5 ? 25 : 75) + 8 * normal(r); } }
  };

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text) e.textContent = text;
    return e;
  }

  function svgEl(tag, attrs, text) {
    var e = document.createElementNS(SVGNS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    return e;
  }

  function fmt(x) { return x.toFixed(2); }

  // An empty chart on the axis from 0 to 100. slim: the narrow layout for phones, with larger text. foot: room under the axis.
  // The heights are small so that the buttons and all three charts fit on a laptop screen together.
  function panel(svg, H, foot, slim) {
    var W = slim ? 360 : 520, pad = 12;
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var g = { W: W, H: H, fs: slim ? 15 : 13, pad: pad, top: 8, base: H - foot, plot: W - pad * 2 };
    g.sx = function (v) { return pad + ((Math.min(HI, Math.max(LO, v)) - LO) / (HI - LO)) * g.plot; };
    g.add = function (tag, attrs, text) { return svg.appendChild(svgEl(tag, attrs, text)); };
    return g;
  }

  // The axis, its title (if any), and a dashed line at the population mean. label: also name that line.
  function axis(g, title, mean, label) {
    g.add("line", { x1: g.pad, x2: g.W - g.pad, y1: g.base, y2: g.base, stroke: INK, "stroke-width": 1.5 });
    [0, 25, 50, 75, 100].forEach(function (t) {
      g.add("line", { x1: g.sx(t), x2: g.sx(t), y1: g.base, y2: g.base + 5, stroke: INK, "stroke-width": 1 });
      g.add("text", { x: g.sx(t), y: g.base + 19, "text-anchor": t === 0 ? "start" : t === 100 ? "end" : "middle",
        "font-size": g.fs, fill: INK }, String(t));
    });
    if (title) g.add("text", { x: g.W / 2, y: g.H - 6, "text-anchor": "middle", "font-size": g.fs, fill: INK }, title);
    var x = g.sx(mean);
    g.add("line", { x1: x, x2: x, y1: g.top, y2: g.base, stroke: "#8a1c4f", "stroke-width": 2, "stroke-dasharray": "5 3" });
    if (label) tag(g, x, "population mean " + fmt(mean), "#8a1c4f");
  }

  // Words beside a vertical line. The white outline keeps them readable where they cross the bars.
  function tag(g, x, words, color) {
    var right = x < g.W * 0.55;
    g.add("text", { x: x + (right ? 6 : -6), y: g.top + g.fs, "text-anchor": right ? "start" : "end", "font-size": g.fs,
      "font-weight": 700, fill: color, stroke: "#ffffff", "stroke-width": 4, "stroke-linejoin": "round", "paint-order": "stroke" }, words);
  }

  function bars(g, counts, max, color) {
    var bw = g.plot / counts.length;
    counts.forEach(function (c, i) {
      var h = (c / max) * (g.base - g.top);
      g.add("rect", { x: g.pad + i * bw + 0.5, y: g.base - h, width: Math.max(bw - 1, 1), height: h, fill: color });
    });
  }

  // Stack dots that would touch: each one goes to the lowest free row.
  function stack(xs, size) {
    var rows = [];
    return xs.map(function (x) {
      var r = 0;
      while (rows[r] && rows[r].some(function (o) { return Math.abs(o - x) < size; })) r++;
      (rows[r] = rows[r] || []).push(x);
      return r;
    });
  }

  // Middle chart: the values of sample s as dots, then a line at their mean. p: how far along its timeline s is, 0 to 1.
  function drawSample(svg, s, p, popMean, slim) {
    var g = panel(svg, 122, 26, slim), r = 5;
    axis(g, "", popMean, false);
    if (!s) {
      g.add("text", { x: g.W / 2, y: g.base / 2 + 8, "text-anchor": "middle", "font-size": g.fs, fill: INK, stroke: "#ffffff",
        "stroke-width": 6, "paint-order": "stroke" }, "The values in your sample will appear here.");
      return;
    }
    var xs = s.values.map(g.sx), rows = stack(xs, 2 * r), high = Math.max.apply(null, rows), n = xs.length;
    var room = g.base - g.top - g.fs - 8 - 2 * r, step = high ? Math.min(2 * r, room / high) : 0;
    if (p >= MEAN) {                                      // behind the dots, so that it hides none of them
      var x = g.sx(s.mean);
      g.add("line", { x1: x, x2: x, y1: g.top, y2: g.base, stroke: s.color, "stroke-width": 4 });
      tag(g, x, "sample mean " + fmt(s.mean), INK);
    }
    for (var i = 0; i < n; i++) {
      var t = (p - DOTS * i / n) / FALL;                  // 0 when this value starts to fall, 1 when it lands
      if (t <= 0) break;
      var y = g.base - r - rows[i] * step;
      if (t < 1) y = r + (y - r) * t * t;
      g.add("circle", { cx: xs[i], cy: y, r: r, fill: s.color, stroke: "#ffffff", "stroke-width": 1 });
    }
  }

  // Bottom chart: one block per sample mean. The newest block keeps its sample's color. counts leaves that block out.
  function drawMeans(svg, counts, s, p, popMean, slim) {
    var g = panel(svg, 146, 44, slim), falling = s && p >= DROP, b = falling ? bin(s.mean) : -1;
    var max = Math.max.apply(null, [8].concat(counts, falling ? counts[b] + 1 : 0));
    bars(g, counts, max, GRAY);
    if (falling) {
      var unit = (g.base - g.top) / max, bw = g.plot / BINS, t = Math.min(1, (p - DROP) / (LAND - DROP));
      var end = g.base - (counts[b] + 1) * unit, h = Math.max(unit, 3);
      g.add("rect", { x: g.pad + b * bw + 0.5, y: end * t * t, width: bw - 1, height: h, fill: s.color });
    }
    axis(g, "Value (the same scale in all three charts)", popMean, true);
  }

  function bin(x) {
    var b = Math.floor(((x - LO) / (HI - LO)) * BINS);
    return Math.min(BINS - 1, Math.max(0, b));
  }

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "ss" + Math.floor(Math.random() * 1e6);
    var NMIN = 2, NMAX = 100;
    var state = { shape: "normal", n: 10, pop: null, lo: 0, hi: 100, popMean: 0, popSd: 0,
                  popCounts: null, meanCounts: null, k: 0, sum: 0, sumsq: 0, sample: null };
    var run = null;                                               // the draw in progress, if any
    var still = window.matchMedia("(prefers-reduced-motion: reduce)");
    // True on a phone-width page: the charts are then drawn narrower, with larger text.
    function narrow() { var w = root.clientWidth; return w > 0 && w < 480; }

    // Controls
    var controls = el("div", { "class": "ss-controls" });
    var g1 = el("div", { "class": "ss-field" });
    g1.appendChild(el("label", { "for": uid + "-shape" }, "Population shape"));
    var sel = el("select", { id: uid + "-shape" });
    for (var key in SHAPES) {
      var o = el("option", { value: key }, SHAPES[key].label);
      sel.appendChild(o);
    }
    g1.appendChild(sel);
    // Sample size: a slider, and a number box for an exact value.
    var g2 = el("div", { "class": "ss-field" });
    g2.appendChild(el("label", { "for": uid + "-n" }, "Sample size (n)"));
    var row = g2.appendChild(el("div", { "class": "ss-row" }));
    var range = el("input", { type: "range", id: uid + "-n", min: String(NMIN), max: String(NMAX), step: "1", value: "10" });
    var num = el("input", { type: "number", "class": "ss-num", id: uid + "-n-box", min: String(NMIN), max: String(NMAX), step: "1", value: "10",
      inputmode: "numeric", "aria-label": "Sample size (n): type a value" });
    row.appendChild(range); row.appendChild(num);
    controls.appendChild(g1);
    controls.appendChild(g2);

    var buttons = el("div", { "class": "ss-buttons" });
    var b1 = el("button", { type: "button", "class": "btn btn-primary" }, "Draw 1 sample");
    var b100 = el("button", { type: "button", "class": "btn btn-primary" }, "Draw 100 samples");
    var bReset = el("button", { type: "button", "class": "btn btn-outline-secondary" }, "Clear samples");
    buttons.appendChild(b1); buttons.appendChild(b100); buttons.appendChild(bReset);

    // Charts
    var popTitle = el("p", { "class": "ss-title" }, "The population (every value in it)");
    var popSvg = svgEl("svg", { viewBox: "0 0 520 106", role: "img", "class": "ss-svg", id: uid + "-pop" });
    var sampleTitle = el("p", { "class": "ss-title" });
    var sampleSvg = svgEl("svg", { viewBox: "0 0 520 122", role: "img", "class": "ss-svg", id: uid + "-sample" });
    var meanTitle = el("p", { "class": "ss-title" });
    var meanSvg = svgEl("svg", { viewBox: "0 0 520 146", role: "img", "class": "ss-svg", id: uid + "-means" });

    // Stats
    var table = el("table", { "class": "ss-table" });
    table.innerHTML =
      "<caption>Numbers for the current simulation</caption>" +
      "<tbody>" +
      "<tr><th scope='row'>Population mean</th><td data-k='pm'></td></tr>" +
      "<tr><th scope='row'>Population standard deviation</th><td data-k='ps'></td></tr>" +
      "<tr><th scope='row'>Samples drawn</th><td data-k='k'></td></tr>" +
      "<tr><th scope='row'>Mean of the sample means</th><td data-k='mm'></td></tr>" +
      "<tr><th scope='row'>Standard error seen in the simulation (SD of the sample means)</th><td data-k='se'></td></tr>" +
      "<tr><th scope='row'>Standard error from the formula (population SD divided by the square root of n)</th><td data-k='sef'></td></tr>" +
      "<tr><th scope='row'>Most recent sample mean</th><td data-k='last'></td></tr>" +
      "</tbody>";
    // The sentence under the table (for everyone), and the same words announced to screen readers after a change.
    var desc = el("p", { "class": "ss-desc" });
    var status = el("div", { "class": "ss-status", role: "status" });

    root.appendChild(controls);
    root.appendChild(buttons);
    root.appendChild(popTitle);
    root.appendChild(popSvg);
    root.appendChild(sampleTitle);
    root.appendChild(sampleSvg);
    root.appendChild(meanTitle);
    root.appendChild(meanSvg);
    root.appendChild(table);
    root.appendChild(desc);
    root.appendChild(status);

    function cell(k) { return table.querySelector("[data-k=" + k + "]"); }

    function describeShape() {
      return SHAPES[state.shape].label.toLowerCase();
    }

    function build() {
      var rng = mulberry32(317);
      var pop = new Array(POP_SIZE), s = 0, ss = 0, lo = Infinity, hi = -Infinity;
      for (var i = 0; i < POP_SIZE; i++) {
        var v = SHAPES[state.shape].draw(rng);
        pop[i] = v; s += v; ss += v * v;
        if (v < lo) lo = v;
        if (v > hi) hi = v;
      }
      state.pop = pop; state.lo = lo; state.hi = hi;
      state.popMean = s / POP_SIZE;
      state.popSd = Math.sqrt(ss / POP_SIZE - state.popMean * state.popMean);
      state.popCounts = new Array(BINS).fill(0);
      for (var j = 0; j < POP_SIZE; j++) state.popCounts[bin(pop[j])]++;
    }

    function resetMeans() {
      if (run) cancelAnimationFrame(run.frame);
      run = null;
      state.meanCounts = new Array(BINS).fill(0);
      state.k = 0; state.sum = 0; state.sumsq = 0; state.sample = null;
    }

    function pick() {
      var values = [], tot = 0;
      for (var i = 0; i < state.n; i++) {
        var v = state.pop[Math.floor(Math.random() * POP_SIZE)];
        values.push(v); tot += v;
      }
      return { values: values, mean: tot / state.n, id: state.k + 1, color: COLORS[state.k % COLORS.length] };
    }

    // Count a finished sample.
    function keep(s) {
      state.meanCounts[bin(s.mean)]++;
      state.k++; state.sum += s.mean; state.sumsq += s.mean * s.mean; state.sample = s;
    }

    // Finish the draw in progress at once.
    function finish() {
      if (!run) return;
      cancelAnimationFrame(run.frame);
      for (; run.done < run.count; run.done++) { keep(run.now); run.now = pick(); }
      run = null;
      numbers();
    }

    function draw(count) {
      finish();
      var size = "sample" + (count === 1 ? "" : "s") + " of size " + state.n + ".";
      run = { count: count, done: 0, now: pick(), t0: performance.now(), ms: 1000 * seconds(count, state.n), frame: 0,
              message: "Drew " + count + " " + size };
      if (still.matches) { var m = run.message; finish(); render(summary(m), true); return; }
      desc.textContent = status.textContent = "Drawing " + count + " " + size;
      run.frame = requestAnimationFrame(tick);
    }

    // When sample i of the draw ends. In a draw of 100 the first few are slow enough to follow, and then they speed up.
    function endOf(i) { return run.ms * Math.sqrt((i + 1) / run.count); }

    function tick(now) {
      var t = now - run.t0, kept = false;
      while (run.done < run.count && t >= endOf(run.done)) {
        keep(run.now); run.done++; kept = true;
        if (run.done < run.count) run.now = pick();
      }
      if (run.done === run.count) { var m = run.message; run = null; render(summary(m), true); return; }
      var from = run.done ? endOf(run.done - 1) : 0, length = endOf(run.done) - from;
      var p = length < 300 ? 1 : Math.max(0, (t - from) / length);     // too quick to follow: show the whole sample
      charts(run.now, p, false);
      if (kept) numbers();
      run.frame = requestAnimationFrame(tick);
    }

    // The three charts. s: the sample to show, p: how far along it is, counted: s is already in the counts.
    function charts(s, p, counted) {
      var slim = narrow(), counts = state.meanCounts.slice();
      if (s && counted) counts[bin(s.mean)]--;
      var g = panel(popSvg, 106, 26, slim), max = Math.max.apply(null, state.popCounts);
      bars(g, state.popCounts, max, "#1f6f8b");
      // While one sample is drawn slowly, light up the bar that each value comes from.
      var i = s ? Math.floor(p / DOTS * s.values.length) : 0;
      if (s && run && run.count === 1 && p < DOTS && run.ms * DOTS / s.values.length > 110) {
        var b = bin(s.values[i]), bw = g.plot / BINS, h = Math.max(4, state.popCounts[b] / max * (g.base - g.top));
        g.add("rect", { x: g.pad + b * bw - 1, y: g.base - h, width: bw + 2, height: h, fill: s.color });
      }
      axis(g, "", state.popMean, true);
      drawSample(sampleSvg, s, p, state.popMean, slim);
      drawMeans(meanSvg, counts, s, p, state.popMean, slim);
      sampleTitle.textContent = s ? "Sample " + s.id + " (" + s.values.length + " values)" : "One sample (none drawn yet)";
      meanTitle.textContent = "The sample means so far (" + state.k + " sample" + (state.k === 1 ? ")" : "s)");
    }

    function numbers() {
      var mm = state.k ? state.sum / state.k : null;
      var se = state.k > 1 ? Math.sqrt(Math.max(0, (state.sumsq - state.k * mm * mm) / (state.k - 1))) : null;
      cell("pm").textContent = fmt(state.popMean);
      cell("ps").textContent = fmt(state.popSd);
      cell("k").textContent = String(state.k);
      cell("mm").textContent = mm === null ? "none yet" : fmt(mm);
      cell("se").textContent = se === null ? "needs at least 2 samples" : fmt(se);
      cell("sef").textContent = fmt(state.popSd / Math.sqrt(state.n));
      cell("last").textContent = state.sample ? fmt(state.sample.mean) : "none yet";
      return { mm: mm, se: se };
    }

    // Everything at rest. message: the sentence to show. announce: also say it to screen readers.
    function render(message, announce) {
      charts(state.sample, 1, true);
      var v = numbers(), beyond = state.lo < LO || state.hi > HI ? " A few values lie beyond the chart and are counted in its end bars." : "";
      popSvg.setAttribute("aria-label",
        "Histogram of the population on an axis from 0 to 100. Shape: " + describeShape() + ". Mean " + fmt(state.popMean) +
        ", marked by a dashed line, and standard deviation " + fmt(state.popSd) + "." + beyond);
      sampleSvg.setAttribute("aria-label", state.sample
        ? "Dot plot of the " + state.n + " values in sample " + state.sample.id + ", on the same axis, with a line at their mean, " + fmt(state.sample.mean) + "."
        : "Dot plot for one sample, on the same axis. No sample drawn yet.");
      meanSvg.setAttribute("aria-label", state.k === 0
        ? "Histogram of sample means on an axis from 0 to 100, with a dashed line at the population mean. No samples drawn yet."
        : "Histogram of " + state.k + " sample means on an axis from 0 to 100, each from a sample of " + state.n + ". Their average is " +
          fmt(v.mm) + (v.se === null ? "." : " and their standard deviation, the standard error, is " + fmt(v.se) + ".") +
          " A dashed line marks the population mean, " + fmt(state.popMean) + ".");
      desc.textContent = message;
      if (announce) status.textContent = message;
    }

    function start() {
      return "No samples drawn yet. The population is " + describeShape() + ", and each sample will have " + state.n + " values.";
    }

    function summary(prefix) {
      var mm = state.k ? state.sum / state.k : 0;
      var se = state.k > 1 ? Math.sqrt(Math.max(0, (state.sumsq - state.k * mm * mm) / (state.k - 1))) : null;
      return prefix + " " + state.k + " sample" + (state.k === 1 ? "" : "s") + " so far. Mean of the sample means " +
        fmt(mm) + (se === null ? "." : ". Standard error " + fmt(se) + ", formula says " + fmt(state.popSd / Math.sqrt(state.n)) + ".");
    }

    // A new sample size clears the samples at once, so the table never mixes two sizes.
    function setN(v, announce) {
      state.n = Math.min(NMAX, Math.max(NMIN, Math.round(v)));
      range.value = String(state.n);
      if (document.activeElement !== num) num.value = String(state.n);
      resetMeans();
      render("Sample size set to " + state.n + ". Samples cleared.", announce);
    }

    sel.addEventListener("change", function () {
      state.shape = sel.value; build(); resetMeans();
      render("Population changed to " + describeShape() + ". Samples cleared.", true);
    });
    range.addEventListener("input", function () { setN(parseInt(range.value, 10), false); });
    range.addEventListener("change", function () { setN(parseInt(range.value, 10), true); });
    num.addEventListener("change", function () {
      var v = parseFloat(num.value);
      var n = isNaN(v) ? state.n : Math.min(NMAX, Math.max(NMIN, Math.round(v)));
      num.value = String(n);                          // shows the value actually used
      if (n !== state.n) setN(n, true);               // the same size keeps the samples
    });
    b1.addEventListener("click", function () { draw(1); });
    b100.addEventListener("click", function () { draw(100); });
    bReset.addEventListener("click", function () { resetMeans(); render("Samples cleared.", true); });

    var wasNarrow = narrow();
    window.addEventListener("resize", function () {
      var now = narrow();
      if (now !== wasNarrow) { wasNarrow = now; if (!run) render(desc.textContent, false); }
    });

    build(); resetMeans(); render(start(), false);
  }

  function ready() {
    var roots = document.querySelectorAll(".sampling-sim");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
