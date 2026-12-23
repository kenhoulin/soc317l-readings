// Outlier explorer: seven made-up values on a number line, one of which you can move.
// Shows how the mean, median, range and standard deviation react. Vanilla JS, no
// dependencies, no network. Usage: <div class="outlier-explorer"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var FIXED = [0, 1, 1, 2, 2, 3];   // six friends' shows since August (made up)
  var START = 3;                    // the seventh friend, the one you can move
  var MIN = 0, MAX = 40;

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

  // Statistics. Sample standard deviation: divide by n - 1.
  function stats(values) {
    var n = values.length, sum = 0, i;
    for (i = 0; i < n; i++) sum += values[i];
    var mean = sum / n;
    var sorted = values.slice().sort(function (a, b) { return a - b; });
    var mid = Math.floor(n / 2);
    var median = n % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
    var ss = 0;
    for (i = 0; i < n; i++) ss += (values[i] - mean) * (values[i] - mean);
    var sd = n > 1 ? Math.sqrt(ss / (n - 1)) : 0;
    return { n: n, mean: mean, median: median, min: sorted[0], max: sorted[n - 1],
             range: sorted[n - 1] - sorted[0], sd: sd, sorted: sorted };
  }

  function fmt(x) { var r = Math.round(x * 100) / 100; return Math.abs(x - Math.round(x)) < 1e-9 ? String(Math.round(x)) : r.toFixed(2); }

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "oe" + Math.floor(Math.random() * 1e6);
    var X0 = 30, X1 = 490, W = 520, H = 190, AXIS = 110;
    function sx(v) { return X0 + ((v - MIN) / (MAX - MIN)) * (X1 - X0); }
    // True on a phone-width page: the chart is then drawn narrower, with larger text.
    function narrow() { var w = root.clientWidth; return w > 0 && w < 480; }

    var moving = START;

    // Controls
    var controls = el("div", { "class": "ox-controls" });
    var f1 = el("div", { "class": "ox-field" });
    f1.appendChild(el("label", { "for": uid + "-slider" }, "Move the seventh friend (shows since August)"));
    var slider = el("input", { type: "range", id: uid + "-slider", min: String(MIN), max: String(MAX), step: "1", value: String(START) });
    f1.appendChild(slider);
    var f2 = el("div", { "class": "ox-field" });
    f2.appendChild(el("label", { "for": uid + "-num" }, "Or type a number from " + MIN + " to " + MAX));
    var num = el("input", { type: "number", id: uid + "-num", min: String(MIN), max: String(MAX), step: "1", value: String(START), inputmode: "numeric" });
    f2.appendChild(num);
    var reset = el("button", { type: "button", "class": "btn btn-outline-secondary" }, "Reset to " + START);
    controls.appendChild(f1); controls.appendChild(f2); controls.appendChild(reset);

    // Chart
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "class": "ox-svg", id: uid + "-svg" });

    // Results table
    var table = el("table", { "class": "ox-table" });
    table.appendChild(el("caption", null, "Numbers for the seven values (updates as you move the slider)"));
    var tbody = el("tbody");
    table.appendChild(tbody);
    var cells = {};
    function addRow(key, label) {
      var tr = el("tr");
      tr.appendChild(el("th", { scope: "row" }, label));
      var td = el("td");
      cells[key] = td;
      tr.appendChild(td);
      tbody.appendChild(tr);
    }
    addRow("values", "The seven values, smallest to largest");
    addRow("mean", "Mean");
    addRow("median", "Median");
    addRow("range", "Range (largest minus smallest)");
    addRow("sd", "Standard deviation (sample, divides by n − 1)");

    var desc = el("p", { "class": "ox-desc", id: uid + "-desc" });
    var status = el("div", { "class": "ox-status", role: "status", "aria-live": "polite" });

    root.appendChild(controls);
    root.appendChild(svg);
    root.appendChild(table);
    root.appendChild(desc);
    root.appendChild(status);

    function allValues() { return FIXED.concat([moving]); }

    function draw(s) {
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      var i, slim = narrow(), fs = slim ? 15 : 13;
      W = slim ? 360 : 520; X1 = W - 30;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      // A label centered on x, pulled in from the edge of the chart when it would be cut off.
      function inside(x, text) { var half = text.length * fs * 0.3 + 4; return Math.max(half, Math.min(W - half, x)); }
      // axis and ticks
      svg.appendChild(svgEl("line", { x1: X0, x2: X1, y1: AXIS, y2: AXIS, stroke: "#1f2933", "stroke-width": 2 }));
      for (var t = MIN; t <= MAX; t++) {
        svg.appendChild(svgEl("line", { x1: sx(t), x2: sx(t), y1: AXIS, y2: AXIS + (t % 10 ? 3 : 6), stroke: "#1f2933", "stroke-width": 1 }));
        if (t % 10) continue;            // only every tenth tick is labeled
        var tl = svgEl("text", { x: sx(t), y: AXIS + 20, "text-anchor": "middle", "font-size": fs, fill: "#1f2933" });
        tl.textContent = String(t);
        svg.appendChild(tl);
      }
      var al = svgEl("text", { x: (X0 + X1) / 2, y: H - 4, "text-anchor": "middle", "font-size": fs, fill: "#1f2933" });
      al.textContent = "Live shows since August";
      svg.appendChild(al);

      // median line (dark) with label above
      var mx = sx(s.median);
      svg.appendChild(svgEl("line", { x1: mx, x2: mx, y1: 30, y2: AXIS, stroke: "#1f2933", "stroke-width": 2, "stroke-dasharray": "5 3" }));
      var ml = svgEl("text", { x: inside(mx, "Median " + fmt(s.median)), y: 22, "text-anchor": "middle", "font-size": fs, "font-weight": 700, fill: "#1f2933" });
      ml.textContent = "Median " + fmt(s.median);
      svg.appendChild(ml);

      // dots, stacked when values repeat. The moving one is a diamond.
      var seen = {};
      var vals = allValues();
      for (i = 0; i < vals.length; i++) {
        var v = vals[i];
        var isMoving = (i === vals.length - 1);
        var stack = seen[v] || 0;
        seen[v] = stack + 1;
        // On the narrow chart one show is only 7.5 units wide, so the marks are smaller and stack closer.
        var cx = sx(v), cy = AXIS - (slim ? 7 : 11) - stack * (slim ? 9 : 17), half = slim ? 5.5 : 6;
        if (isMoving) {
          svg.appendChild(svgEl("polygon", {
            points: (cx) + "," + (cy - half) + " " + (cx + half) + "," + cy + " " + cx + "," + (cy + half) + " " + (cx - half) + "," + cy,
            fill: "#8a1c4f", stroke: "#ffffff", "stroke-width": slim ? 1 : 1.5
          }));
        } else {
          svg.appendChild(svgEl("circle", { cx: cx, cy: cy, r: slim ? 3.7 : 5, fill: "#1f6f8b", stroke: "#ffffff", "stroke-width": slim ? 1 : 1.5 }));
        }
      }

      // mean marker (triangle under the axis) with label
      var ax = sx(s.mean);
      svg.appendChild(svgEl("polygon", {
        points: ax + "," + (AXIS + 4) + " " + (ax - 8) + "," + (AXIS + 20) + " " + (ax + 8) + "," + (AXIS + 20),
        fill: "#8a3d00"
      }));
      var al2 = svgEl("text", { x: inside(ax, "Mean " + fmt(s.mean)), y: AXIS + 38, "text-anchor": "middle", "font-size": fs, "font-weight": 700, fill: "#8a3d00" });
      al2.textContent = "Mean " + fmt(s.mean);
      svg.appendChild(al2);
    }

    function describe(s) {
      return "Seven values: " + s.sorted.join(", ") + ". The movable value is " + moving + ". " +
        "Mean " + fmt(s.mean) + ", median " + fmt(s.median) + ", range " + s.range +
        ", standard deviation " + fmt(s.sd) + ".";
    }

    function update(announce) {
      var s = stats(allValues());
      draw(s);
      cells.values.textContent = s.sorted.join(", ");
      cells.mean.textContent = fmt(s.mean);
      cells.median.textContent = fmt(s.median);
      cells.range.textContent = String(s.range);
      cells.sd.textContent = fmt(s.sd);
      var text = describe(s);
      desc.textContent = text;
      svg.setAttribute("aria-label", "Number line from " + MIN + " to " + MAX + ". Dots at " +
        s.sorted.join(", ") + ". Mean marked at " + fmt(s.mean) + ", median marked at " + fmt(s.median) + ".");
      if (announce) status.textContent = text;
    }

    function clamp(v) { return Math.min(MAX, Math.max(MIN, Math.round(v))); }

    slider.addEventListener("input", function () {
      moving = clamp(parseFloat(slider.value));
      num.value = String(moving);
      update(false);
    });
    slider.addEventListener("change", function () {
      moving = clamp(parseFloat(slider.value));
      num.value = String(moving);
      update(true);
    });
    function fromNumber(announce) {
      var v = parseFloat(num.value);
      if (isNaN(v)) return;            // empty or partly typed: wait
      moving = clamp(v);
      slider.value = String(moving);
      update(announce);
    }
    num.addEventListener("input", function () { fromNumber(false); });
    num.addEventListener("change", function () {
      fromNumber(true);
      num.value = String(moving);      // show the clamped value
    });
    reset.addEventListener("click", function () {
      moving = START;
      slider.value = String(START);
      num.value = String(START);
      update(true);
    });

    var wasNarrow = narrow();
    window.addEventListener("resize", function () {
      var now = narrow();
      if (now !== wasNarrow) { wasNarrow = now; update(false); }
    });
    update(false);
  }

  function ready() {
    var roots = document.querySelectorAll(".outlier-explorer");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
