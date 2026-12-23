// Axis explorer (chapter 05): two made-up rents drawn as bars. The reader chooses where the
// vertical axis starts and watches a 5 percent difference grow or shrink on the page.
// Vanilla JS, no dependencies, no network.
// Usage: <div class="ch05-axis"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var LAST = 1180, THIS = 1240;     // monthly rent, last year and this year (made up)
  var TOP = 1260;                   // top of the vertical axis
  var MIN = 0, MAX = 1170, STEP = 10;
  var FLYER = 1160;                 // where the flyer in section 1 starts its axis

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
  function money(v) { return "$" + String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ","); }
  // "times as tall": two decimals near 1 (1.05), one decimal otherwise (4.0)
  function fmt1(x) { return Math.abs(x - Math.round(x)) < 1e-9 ? String(Math.round(x)) : x < 1.5 ? x.toFixed(2) : (Math.round(x * 10) / 10).toFixed(1); }

  // The arithmetic of the chart. start = the value at the bottom of the vertical axis.
  function compute(start) {
    var hLast = LAST - start, hThis = THIS - start;
    return {
      start: start,
      hLast: hLast,                       // drawn height of each bar, in dollars above the axis start
      hThis: hThis,
      looks: hThis / hLast,               // how many times as tall the second bar is drawn
      real: THIS / LAST,                  // how many times as large the second rent is
      diff: THIS - LAST,
      pct: 100 * (THIS - LAST) / LAST
    };
  }

  // Tick step of the form 1, 2 or 5 times a power of ten, giving at most seven steps.
  function niceStep(span) {
    var k = Math.pow(10, Math.floor(Math.log(span / 5) / Math.LN10));
    var m = [1, 2, 5, 10];
    for (var i = 0; i < m.length; i++) if (span / (m[i] * k) <= 7) return m[i] * k;
    return 10 * k;
  }

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "ax" + Math.floor(Math.random() * 1e6);
    var W = 520, H = 352, L = 78, R = 500, T = 40, B = 262;
    // True on a phone-width page: the chart is then drawn narrower, with larger text.
    function narrow() { var w = root.clientWidth; return w > 0 && w < 480; }
    var start = FLYER;

    var controls = el("div", { "class": "ax-controls" });
    var f1 = el("div", { "class": "ax-field" });
    f1.appendChild(el("label", { "for": uid + "-slider" }, "Where the vertical axis starts (dollars)"));
    var slider = el("input", { type: "range", id: uid + "-slider", min: String(MIN), max: String(MAX), step: String(STEP), value: String(start) });
    f1.appendChild(slider);
    var f2 = el("div", { "class": "ax-field" });
    f2.appendChild(el("label", { "for": uid + "-num" }, "Or type a number from " + MIN + " to " + MAX + ", in steps of " + STEP));
    var num = el("input", { type: "number", id: uid + "-num", min: String(MIN), max: String(MAX), step: String(STEP), value: String(start), inputmode: "numeric" });
    f2.appendChild(num);
    var bZero = el("button", { type: "button", "class": "btn btn-outline-secondary" }, "Start the axis at $0");
    var bFlyer = el("button", { type: "button", "class": "btn btn-outline-secondary" }, "Flyer version (" + money(FLYER) + ")");
    controls.appendChild(f1); controls.appendChild(f2); controls.appendChild(bZero); controls.appendChild(bFlyer);

    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "class": "ax-svg" });

    var list = el("dl", { "class": "ax-results" });
    var cells = {};
    function addRow(key, label) {
      var d = el("div");
      d.appendChild(el("dt", null, label));
      cells[key] = el("dd");
      d.appendChild(cells[key]);
      list.appendChild(d);
    }
    addRow("real", "The numbers (they never change)");
    addRow("start", "The vertical axis starts at");
    addRow("heights", "Height of each bar above the start of the axis");
    addRow("looks", "How the chart looks");

    var desc = el("p", { "class": "ax-desc" });
    var status = el("div", { "class": "ax-status", role: "status", "aria-live": "polite" });

    root.appendChild(controls);
    root.appendChild(svg);
    root.appendChild(list);
    root.appendChild(desc);
    root.appendChild(status);

    function draw(c) {
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      var slim = narrow(), fs = slim ? 15 : 13;
      W = slim ? 360 : 520; R = W - 20; H = slim ? 372 : 352;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      function sy(v) { return B - (v - c.start) / (TOP - c.start) * (B - T); }
      svg.appendChild(svgEl("rect", { x: 0, y: 0, width: W, height: H, fill: "#ffffff" }));
      svg.appendChild(svgEl("text", { x: W / 2, y: 22, "text-anchor": "middle", "font-size": 15, "font-weight": 700, fill: "#1f2933" },
        "Monthly rent, same unit"));
      var step = niceStep(TOP - c.start);
      var ticks = [c.start];
      for (var v = Math.ceil((c.start + step * 0.35) / step) * step; v <= TOP + 1e-9; v += step) ticks.push(v);
      for (var i = 0; i < ticks.length; i++) {
        var y = sy(ticks[i]);
        svg.appendChild(svgEl("line", { x1: L, x2: R, y1: y, y2: y, stroke: "#d5dbe1", "stroke-width": 1 }));
        svg.appendChild(svgEl("text", { x: L - 8, y: y + 5, "text-anchor": "end", "font-size": fs,
          "font-weight": i === 0 ? 700 : 400, fill: i === 0 && c.start > 0 ? "#8a1c4f" : "#1f2933" }, money(ticks[i])));
      }
      var band = (R - L) / 2, bw = band * 0.5;
      var bars = [["Last year", LAST, "#4a5560"], ["This year", THIS, "#8a3d00"]];
      for (var j = 0; j < bars.length; j++) {
        var bx = L + j * band + (band - bw) / 2, by = sy(bars[j][1]);
        svg.appendChild(svgEl("rect", { x: bx, y: by, width: bw, height: B - by, fill: bars[j][2] }));
        svg.appendChild(svgEl("text", { x: bx + bw / 2, y: by - 6, "text-anchor": "middle", "font-size": fs, "font-weight": 700, fill: "#1f2933" }, money(bars[j][1])));
        svg.appendChild(svgEl("text", { x: bx + bw / 2, y: B + 20, "text-anchor": "middle", "font-size": fs, fill: "#1f2933" }, bars[j][0]));
      }
      svg.appendChild(svgEl("line", { x1: L, x2: R, y1: B, y2: B, stroke: "#1f2933", "stroke-width": 2 }));
      svg.appendChild(svgEl("line", { x1: L, x2: L, y1: T - 6, y2: B, stroke: "#1f2933", "stroke-width": 1.5 }));
      svg.appendChild(svgEl("text", { x: 16, y: (T + B) / 2, "text-anchor": "middle", "font-size": fs, fill: "#4a5560",
        transform: "rotate(-90 16 " + ((T + B) / 2) + ")" }, "Monthly rent"));
      svg.appendChild(svgEl("text", { x: (L + R) / 2, y: B + 42, "text-anchor": "middle", "font-size": fs, fill: "#4a5560" },
        "Lease year"));
      svg.appendChild(svgEl("text", { x: (L + R) / 2, y: H - (slim ? 48 : 30), "text-anchor": "middle", "font-size": fs, fill: "#4a5560" },
        c.start > 0 ? "The axis does not start at zero" : "The axis starts at zero"));
      // One line on a wide chart, two on a narrow one.
      (slim ? ["The second bar is drawn", fmt1(c.looks) + " times as tall as the first"]
            : ["The second bar is drawn " + fmt1(c.looks) + " times as tall as the first"]).forEach(function (line, i, all) {
        svg.appendChild(svgEl("text", { x: (L + R) / 2, y: H - 10 - (all.length - 1 - i) * 19, "text-anchor": "middle", "font-size": fs, "font-weight": 700, fill: "#1f2933" }, line));
      });
    }

    function describe(c) {
      return "The vertical axis starts at " + money(c.start) + ". The bar for this year is drawn " + fmt1(c.looks) +
        " times as tall as the bar for last year. The rent itself is " + c.real.toFixed(2) +
        " times as large: " + money(LAST) + " and " + money(THIS) + ", a difference of " + money(c.diff) +
        ", about " + Math.round(c.pct) + " percent.";
    }

    function update(announce) {
      var c = compute(start);
      draw(c);
      cells.real.textContent = money(LAST) + " last year and " + money(THIS) + " this year: " + money(c.diff) +
        " more, about " + Math.round(c.pct) + " percent";
      cells.start.textContent = money(c.start);
      cells.heights.textContent = money(c.hLast) + " and " + money(c.hThis);
      cells.looks.textContent = "The second bar is " + fmt1(c.looks) + " times as tall as the first";
      var text = describe(c);
      desc.textContent = text;
      svg.setAttribute("aria-label", "Bar chart of two rents. " + text);
      if (announce) status.textContent = text;
    }

    function clamp(v) { return Math.min(MAX, Math.max(MIN, Math.round(v / STEP) * STEP)); }
    function set(v, announce) {
      start = clamp(v);
      slider.value = String(start);
      num.value = String(start);
      update(announce);
    }

    slider.addEventListener("input", function () { start = clamp(parseFloat(slider.value)); num.value = String(start); update(false); });
    slider.addEventListener("change", function () { set(parseFloat(slider.value), true); });
    num.addEventListener("input", function () {
      var v = parseFloat(num.value);
      if (isNaN(v) || !num.validity.valid) return;   // empty, partly typed, out of range or off step: wait
      start = clamp(v); slider.value = String(start); update(false);
    });
    num.addEventListener("change", function () {
      var v = parseFloat(num.value);
      set(isNaN(v) ? start : v, true);     // also shows the clamped value
    });
    bZero.addEventListener("click", function () { set(0, true); });
    bFlyer.addEventListener("click", function () { set(FLYER, true); });

    var wasNarrow = narrow();
    window.addEventListener("resize", function () {
      var now = narrow();
      if (now !== wasNarrow) { wasNarrow = now; update(false); }
    });
    update(false);
  }

  function ready() {
    var roots = document.querySelectorAll(".ch05-axis");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (typeof document === "undefined") {           // loaded outside a browser, for testing the arithmetic
    if (typeof module !== "undefined") module.exports = { compute: compute, niceStep: niceStep };
    else if (typeof globalThis !== "undefined") globalThis.ch05Axis = { compute: compute, niceStep: niceStep };
    return;
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
