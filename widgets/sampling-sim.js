// Sampling-distribution simulator. Vanilla JS, no dependencies, no network.
// Usage: <div class="sampling-sim"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var POP_SIZE = 100000;
  var BINS = 40;
  var LO = 0, HI = 100;             // both charts run from 0 to 100; the few values beyond go in the end bars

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

  // One histogram on the axis from 0 to 100, with a labeled dashed line at the population mean.
  // slim: the narrow layout for phones, with larger text.
  // extra: height kept free under the axis title (the population chart shows the latest single sample there).
  function histogram(svg, counts, mean, color, title, slim, extra) {
    var W = slim ? 360 : 520, fs = slim ? 15 : 13, H = 192, padL = 12, padB = 44, padT = 10;
    svg.setAttribute("viewBox", "0 0 " + W + " " + (H + (extra || 0)));
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var plot = W - padL * 2, base = H - padB;
    function sx(v) { return padL + ((v - LO) / (HI - LO)) * plot; }
    var max = 1;
    for (var i = 0; i < counts.length; i++) if (counts[i] > max) max = counts[i];
    var bw = plot / counts.length;
    for (var j = 0; j < counts.length; j++) {
      var h = (counts[j] / max) * (base - padT);
      svg.appendChild(svgEl("rect", { x: padL + j * bw + 0.5, y: base - h, width: Math.max(bw - 1, 1), height: h, fill: color }));
    }
    svg.appendChild(svgEl("line", { x1: padL, x2: W - padL, y1: base, y2: base, stroke: "#1f2933", "stroke-width": 1.5 }));
    [0, 25, 50, 75, 100].forEach(function (t) {
      svg.appendChild(svgEl("line", { x1: sx(t), x2: sx(t), y1: base, y2: base + 5, stroke: "#1f2933", "stroke-width": 1 }));
      svg.appendChild(svgEl("text", { x: sx(t), y: base + 19, "text-anchor": t === 0 ? "start" : t === 100 ? "end" : "middle",
        "font-size": fs, fill: "#1f2933" }, String(t)));
    });
    svg.appendChild(svgEl("text", { x: W / 2, y: H - 6, "text-anchor": "middle", "font-size": fs, fill: "#1f2933" }, title));
    var mx = sx(mean), right = mx < W * 0.55;
    svg.appendChild(svgEl("line", { x1: mx, x2: mx, y1: padT, y2: base, stroke: "#8a1c4f", "stroke-width": 2, "stroke-dasharray": "5 3" }));
    // The label has a white outline, so it stays readable where it crosses the bars.
    svg.appendChild(svgEl("text", { x: mx + (right ? 6 : -6), y: padT + fs, "text-anchor": right ? "start" : "end", "font-size": fs,
      "font-weight": 700, fill: "#8a1c4f", stroke: "#ffffff", "stroke-width": 4, "stroke-linejoin": "round", "paint-order": "stroke" },
      "population mean " + fmt(mean)));
  }

  // The values of one sample as ticks on the 0-to-100 axis below the population chart, with a triangle at their mean.
  function sampleTicks(svg, values, slim) {
    var W = slim ? 360 : 520, fs = slim ? 15 : 13, padL = 12, plot = W - padL * 2, tot = 0;
    function sx(v) { return padL + ((Math.min(HI, Math.max(LO, v)) - LO) / (HI - LO)) * plot; }
    for (var i = 0; i < values.length; i++) {
      tot += values[i];
      svg.appendChild(svgEl("line", { x1: sx(values[i]), x2: sx(values[i]), y1: 214, y2: 228, stroke: "#1f2933", "stroke-width": 1.5 }));
    }
    var m = tot / values.length, mx = sx(m);
    svg.appendChild(svgEl("path", { d: "M" + mx + " 229 l7 11 h-14 z", fill: "#8a3d00" }));
    svg.appendChild(svgEl("text", { x: W / 2, y: 208, "text-anchor": "middle", "font-size": fs, fill: "#1f2933" },
      "This sample (" + values.length + " values), \u25B2 mean " + fmt(m)));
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
                  popCounts: null, meanCounts: null, k: 0, sum: 0, sumsq: 0, last: null, sample: null };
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
    var popSvg = svgEl("svg", { viewBox: "0 0 520 192", role: "img", "class": "ss-svg", id: uid + "-pop" });
    var meanTitle = el("p", { "class": "ss-title" }, "Distribution of the sample means so far");
    var meanSvg = svgEl("svg", { viewBox: "0 0 520 192", role: "img", "class": "ss-svg", id: uid + "-means" });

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
      state.meanCounts = new Array(BINS).fill(0);
      state.k = 0; state.sum = 0; state.sumsq = 0; state.last = null; state.sample = null;
    }

    function draw(count) {
      for (var c = 0; c < count; c++) {
        var tot = 0, values = [];
        for (var i = 0; i < state.n; i++) {
          var v = state.pop[Math.floor(Math.random() * POP_SIZE)];
          values.push(v); tot += v;
        }
        var m = tot / state.n;
        state.sample = count === 1 ? values : null;
        state.meanCounts[bin(m)]++;
        state.k++; state.sum += m; state.sumsq += m * m; state.last = m;
      }
    }

    // message: the sentence to show. announce: also say it to screen readers.
    function render(message, announce) {
      var slim = narrow();
      histogram(popSvg, state.popCounts, state.popMean, "#1f6f8b", "Value", slim, 52);
      if (state.sample) sampleTicks(popSvg, state.sample, slim);
      histogram(meanSvg, state.meanCounts, state.popMean, "#8a3d00", "Sample mean", slim);
      var mm = state.k ? state.sum / state.k : null;
      var se = state.k > 1 ? Math.sqrt(Math.max(0, (state.sumsq - state.k * mm * mm) / (state.k - 1))) : null;
      var sef = state.popSd / Math.sqrt(state.n);
      cell("pm").textContent = fmt(state.popMean);
      cell("ps").textContent = fmt(state.popSd);
      cell("k").textContent = String(state.k);
      cell("mm").textContent = mm === null ? "none yet" : fmt(mm);
      cell("se").textContent = se === null ? "needs at least 2 samples" : fmt(se);
      cell("sef").textContent = fmt(sef);
      cell("last").textContent = state.last === null ? "none yet" : fmt(state.last);

      var beyond = state.lo < LO || state.hi > HI ? " A few values lie beyond the chart and are counted in its end bars." : "";
      popSvg.setAttribute("aria-label",
        "Histogram of the population on an axis from 0 to 100. Shape: " + describeShape() + ". Mean " + fmt(state.popMean) +
        ", marked by a dashed line, and standard deviation " + fmt(state.popSd) + "." + beyond +
        (state.sample ? " Below the axis, ticks mark the " + state.sample.length + " values of the sample just drawn, and a triangle marks their mean, " +
          fmt(state.last) + "." : ""));
      meanSvg.setAttribute("aria-label", state.k === 0
        ? "Histogram of sample means on an axis from 0 to 100, with a dashed line at the population mean. No samples drawn yet."
        : "Histogram of " + state.k + " sample means on an axis from 0 to 100, each from a sample of " + state.n + ". Their average is " +
          fmt(mm) + (se === null ? "." : " and their standard deviation, the standard error, is " + fmt(se) + ".") +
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
    b1.addEventListener("click", function () { draw(1); render(summary("Drew 1 sample of size " + state.n + "."), true); });
    b100.addEventListener("click", function () { draw(100); render(summary("Drew 100 samples of size " + state.n + "."), true); });
    bReset.addEventListener("click", function () { resetMeans(); render("Samples cleared.", true); });

    var wasNarrow = narrow();
    window.addEventListener("resize", function () {
      var now = narrow();
      if (now !== wasNarrow) { wasNarrow = now; render(desc.textContent, false); }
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
