// Sampling-distribution simulator. Vanilla JS, no dependencies, no network.
// Usage: <div class="sampling-sim"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var POP_SIZE = 100000;
  var BINS = 40;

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
    skewed: { label: "Right-skewed", draw: function (r) { return Math.min(100, -20 * Math.log(1 - r())); } },
    uniform: { label: "Uniform (flat)", draw: function (r) { return 100 * r(); } },
    bimodal: { label: "Two humps", draw: function (r) { return (r() < 0.5 ? 25 : 75) + 8 * normal(r); } }
  };

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text) e.textContent = text;
    return e;
  }

  function svgEl(tag, attrs) {
    var e = document.createElementNS(SVGNS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    return e;
  }

  function fmt(x) { return x.toFixed(2); }

  function histogram(svg, counts, lo, hi, marker, color) {
    var W = 520, H = 170, padL = 8, padB = 24, padT = 8;
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var max = 1;
    for (var i = 0; i < counts.length; i++) if (counts[i] > max) max = counts[i];
    var bw = (W - padL * 2) / counts.length;
    for (var j = 0; j < counts.length; j++) {
      var h = (counts[j] / max) * (H - padB - padT);
      svg.appendChild(svgEl("rect", {
        x: padL + j * bw + 0.5, y: H - padB - h, width: Math.max(bw - 1, 1), height: h, fill: color
      }));
    }
    svg.appendChild(svgEl("line", { x1: padL, x2: W - padL, y1: H - padB, y2: H - padB, stroke: "#1f2933", "stroke-width": 1 }));
    var ticks = [lo, (lo + hi) / 2, hi];
    var anchors = ["start", "middle", "end"];
    var xs = [padL, W / 2, W - padL];
    for (var t = 0; t < 3; t++) {
      var tx = svgEl("text", { x: xs[t], y: H - 6, "text-anchor": anchors[t], "font-size": 13, fill: "#1f2933" });
      tx.textContent = String(Math.round(ticks[t]));
      svg.appendChild(tx);
    }
    if (marker !== null) {
      var mx = padL + ((marker - lo) / (hi - lo)) * (W - padL * 2);
      svg.appendChild(svgEl("line", { x1: mx, x2: mx, y1: padT, y2: H - padB, stroke: "#8a1c4f", "stroke-width": 2, "stroke-dasharray": "5 3" }));
    }
  }

  function bin(x, lo, hi) {
    var b = Math.floor(((x - lo) / (hi - lo)) * BINS);
    return Math.min(BINS - 1, Math.max(0, b));
  }

  function init(root) {
    var uid = "ss" + Math.floor(Math.random() * 1e6);
    var state = { shape: "normal", n: 10, pop: null, lo: 0, hi: 100, popMean: 0, popSd: 0,
                  popCounts: null, meanCounts: null, k: 0, sum: 0, sumsq: 0, last: null };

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
    var g2 = el("div", { "class": "ss-field" });
    g2.appendChild(el("label", { "for": uid + "-n" }, "Sample size (n): "));
    var nOut = el("output", { "for": uid + "-n", id: uid + "-nout" }, "10");
    g2.lastChild.appendChild(nOut);
    var range = el("input", { type: "range", id: uid + "-n", min: "2", max: "100", step: "1", value: "10" });
    g2.appendChild(range);
    controls.appendChild(g1);
    controls.appendChild(g2);

    var buttons = el("div", { "class": "ss-buttons" });
    var b1 = el("button", { type: "button", "class": "btn btn-primary" }, "Draw 1 sample");
    var b100 = el("button", { type: "button", "class": "btn btn-primary" }, "Draw 100 samples");
    var bReset = el("button", { type: "button", "class": "btn btn-outline-secondary" }, "Reset");
    buttons.appendChild(b1); buttons.appendChild(b100); buttons.appendChild(bReset);

    // Charts
    var popTitle = el("p", { "class": "ss-title" }, "The population (every value in it)");
    var popSvg = svgEl("svg", { viewBox: "0 0 520 170", role: "img", "class": "ss-svg", id: uid + "-pop" });
    var meanTitle = el("p", { "class": "ss-title" }, "Distribution of the sample means so far");
    var meanSvg = svgEl("svg", { viewBox: "0 0 520 170", role: "img", "class": "ss-svg", id: uid + "-means" });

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
    var status = el("div", { "class": "ss-status", role: "status", "aria-live": "polite" });

    root.appendChild(controls);
    root.appendChild(buttons);
    root.appendChild(popTitle);
    root.appendChild(popSvg);
    root.appendChild(meanTitle);
    root.appendChild(meanSvg);
    root.appendChild(table);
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
      for (var j = 0; j < POP_SIZE; j++) state.popCounts[bin(pop[j], lo, hi)]++;
    }

    function resetMeans() {
      state.meanCounts = new Array(BINS).fill(0);
      state.k = 0; state.sum = 0; state.sumsq = 0; state.last = null;
    }

    function draw(count) {
      for (var c = 0; c < count; c++) {
        var tot = 0;
        for (var i = 0; i < state.n; i++) tot += state.pop[Math.floor(Math.random() * POP_SIZE)];
        var m = tot / state.n;
        state.meanCounts[bin(m, state.lo, state.hi)]++;
        state.k++; state.sum += m; state.sumsq += m * m; state.last = m;
      }
    }

    function render(message) {
      histogram(popSvg, state.popCounts, state.lo, state.hi, state.popMean, "#1f6f8b");
      histogram(meanSvg, state.meanCounts, state.lo, state.hi, state.popMean, "#8a3d00");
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

      popSvg.setAttribute("aria-label",
        "Histogram of the population, which is " + describeShape() + ". Mean " + fmt(state.popMean) +
        ", standard deviation " + fmt(state.popSd) + ". Values run from " + Math.round(state.lo) + " to " + Math.round(state.hi) + ".");
      meanSvg.setAttribute("aria-label", state.k === 0
        ? "Histogram of sample means. No samples drawn yet."
        : "Histogram of " + state.k + " sample means, each from a sample of " + state.n + ". Their average is " +
          fmt(mm) + (se === null ? "." : " and their standard deviation, the standard error, is " + fmt(se) + "."));
      if (message) status.textContent = message;
    }

    function summary(prefix) {
      var mm = state.k ? state.sum / state.k : 0;
      var se = state.k > 1 ? Math.sqrt(Math.max(0, (state.sumsq - state.k * mm * mm) / (state.k - 1))) : null;
      return prefix + " " + state.k + " sample" + (state.k === 1 ? "" : "s") + " so far. Mean of the sample means " +
        fmt(mm) + (se === null ? "." : ". Standard error " + fmt(se) + ", formula says " + fmt(state.popSd / Math.sqrt(state.n)) + ".");
    }

    sel.addEventListener("change", function () {
      state.shape = sel.value; build(); resetMeans();
      render("Population changed to " + describeShape() + ". Samples cleared.");
    });
    range.addEventListener("input", function () {
      state.n = parseInt(range.value, 10);
      nOut.textContent = String(state.n);
    });
    range.addEventListener("change", function () {
      resetMeans();
      render("Sample size set to " + state.n + ". Samples cleared.");
    });
    b1.addEventListener("click", function () { draw(1); render(summary("Drew 1 sample of size " + state.n + ".")); });
    b100.addEventListener("click", function () { draw(100); render(summary("Drew 100 samples of size " + state.n + ".")); });
    bReset.addEventListener("click", function () { resetMeans(); render("Samples cleared."); });

    build(); resetMeans(); render("");
  }

  function ready() {
    var roots = document.querySelectorAll(".sampling-sim");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
