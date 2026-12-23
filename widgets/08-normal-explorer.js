// Normal curve explorer: bus trip times. Vanilla JS, no dependencies, no network, nothing stored.
// Usage: <div class="normal-explorer"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var count = 0;

  // Standard normal CDF (Hart's algorithm as given by West, 2005; double precision).
  function ncdf(x) {
    var z = Math.abs(x), c = 0;
    if (z <= 37) {
      var e = Math.exp(-z * z / 2);
      if (z < 7.07106781186547) {
        var n = 3.52624965998911e-2 * z + 0.700383064443688;
        n = n * z + 6.37396220353165; n = n * z + 33.912866078383; n = n * z + 112.079291497871;
        n = n * z + 221.213596169931; n = n * z + 220.206867912376;
        var d = 8.83883476483184e-2 * z + 1.75566716318264;
        d = d * z + 16.064177579207; d = d * z + 86.7807322029461; d = d * z + 296.564248779674;
        d = d * z + 637.333633378831; d = d * z + 793.826512519948; d = d * z + 440.413735824752;
        c = e * n / d;
      } else {
        var f = z + 0.65; f = z + 4 / f; f = z + 3 / f; f = z + 2 / f; f = z + 1 / f;
        c = e / f / 2.506628274631;
      }
    }
    return x > 0 ? 1 - c : c;
  }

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

  // Fixed decimals, with a real minus sign and no "minus zero".
  function num(x, d) {
    var s = x.toFixed(d);
    if (/^-0(\.0+)?$/.test(s)) s = s.slice(1);
    return s.replace("-", "\u2212");
  }

  function field(box, id, text) {
    var f = el("div", { "class": "ne-field" });
    var lab = el("label", { "for": id }, text);
    f.appendChild(lab);
    box.appendChild(f);
    return { wrap: f, label: lab };
  }

  // A slider. With typed = true it also gets a number box, so an exact value can be typed. Otherwise its value
  // is shown beside the label (hidden from screen readers, which hear the slider's own value).
  function slider(box, id, text, min, max, step, value, typed) {
    var f = field(box, id, text), out = null, num = null;
    var input = el("input", { type: "range", id: id, min: String(min), max: String(max), step: String(step), value: String(value) });
    input.value = String(value);
    var row = f.wrap.appendChild(el("div", { "class": "ne-row" }));
    row.appendChild(input);
    if (typed) {
      num = el("input", { type: "number", "class": "ne-num", id: id + "-box", min: String(min), max: String(max), step: String(step),
        value: String(value), inputmode: "decimal", "aria-label": text + ": type a value" });
      row.appendChild(num);
      // A typed value is used when it is finished (Enter, or leaving the box), not on every keystroke:
      // a half-typed "4" on the way to "40" must not push the other value around.
      num.addEventListener("change", function () {
        var v = parseFloat(num.value);
        if (!isNaN(v)) {
          v = Math.min(max, Math.max(min, min + Math.round((v - min) / step) * step));
          input.value = String(+v.toFixed(2));
          input.dispatchEvent(new Event("input", { bubbles: true }));
        }
        num.value = input.value;                      // shows the value actually used
      });
    } else {
      f.label.appendChild(document.createTextNode(": "));
      out = f.label.appendChild(el("span", { "class": "ne-val", "aria-hidden": "true" }));
    }
    function show(s) {
      if (out) out.textContent = s;
      if (num && document.activeElement !== num) num.value = input.value;
    }
    return { input: input, show: show, num: num, label: f.label, wrap: f.wrap, start: String(value) };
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
    var table = el("table", { "class": "ne-table" });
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

  // The plot is wider than the value sliders (5 to 80), so tails and their shading stay on the chart.
  var XMIN = -15, XMAX = 90, YMAX = 0.205;

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "ne" + (++count) + "-" + Math.floor(Math.random() * 1e6);
    var W = 540, H = 340, X0 = 20, X1 = 520, Y0 = 262, Y1 = 46;
    function sx(v) { return X0 + (v - XMIN) / (XMAX - XMIN) * (X1 - X0); }
    function sy(v) { return Y0 - v / YMAX * (Y0 - Y1); }

    var controls = el("div", { "class": "ne-controls" });
    var mean = slider(controls, uid + "-mean", "Mean (minutes)", 20, 50, 1, 35);
    var sd = slider(controls, uid + "-sd", "Standard deviation (minutes)", 2, 10, 1, 5);
    var mode = select(controls, uid + "-mode", "Shaded area",
      [["below", "Below a value"], ["above", "Above a value"], ["between", "Between two values"]], "below");
    var v1 = slider(controls, uid + "-v1", "Value (minutes)", 5, 80, 1, 40, true);
    var v2 = slider(controls, uid + "-v2", "Upper value (minutes)", 5, 80, 1, 45, true);
    var reset = el("button", { type: "button", "class": "btn btn-outline-secondary ne-reset" }, "Reset");
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "class": "ne-svg" });
    var t = makeTable("The shaded area", [["z", "z-score"], ["area", "Shaded area"], ["excel", "Excel formula"]]);
    var zHead = t.cells.z.parentNode.firstChild;
    var desc = el("p", { "class": "ne-desc" });
    var note = el("p", { "class": "ne-note" }, "Part of this curve is below 0 minutes. A real trip cannot take negative time.");
    // Announcements for screen readers: the sentence, once the reader's changes pause. Not shown.
    var status = el("div", { "class": "ne-status", role: "status" });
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
    [controls, reset, svg, note, t.table, desc, status].forEach(function (n) { root.appendChild(n); });

    function update() {
      var m = +mean.input.value, s = +sd.input.value, kind = mode.input.value;
      var a = +v1.input.value, b = +v2.input.value, between = kind === "between";

      mean.show(m + " minutes");
      sd.show(s + " minutes");
      var v1Name = between ? "Lower value (minutes)" : "Value (minutes)";
      v1.label.firstChild.nodeValue = v1Name;
      v1.num.setAttribute("aria-label", v1Name + ": type a value");
      v1.show(); v2.show();
      v2.wrap.hidden = !between;
      [mean, sd, v1, v2].forEach(function (c) { c.input.setAttribute("aria-valuetext", c.input.value + " minutes"); });

      var za = (a - m) / s, zb = (b - m) / s;
      var area, from, to, formula, words;
      var args = "," + m + "," + s + ",TRUE)";
      if (kind === "below") {
        area = ncdf(za); from = XMIN; to = a;
        formula = "=NORM.DIST(" + a + args; words = "less than " + a + " minutes";
      } else if (kind === "above") {
        area = ncdf(-za); from = a; to = XMAX;
        formula = "=1-NORM.DIST(" + a + args; words = "more than " + a + " minutes";
      } else {
        area = ncdf(zb) - ncdf(za); from = a; to = b;
        formula = "=NORM.DIST(" + b + args + "-NORM.DIST(" + a + args; words = "between " + a + " and " + b + " minutes";
      }
      var pct = 100 * area < 0.05 ? "less than 0.1%" : (100 * area).toFixed(1) + "%";
      note.hidden = m - 3 * s >= 0;

      zHead.textContent = between ? "z-scores" : "z-score";
      t.cells.z.textContent = between ? num(za, 2) + " and " + num(zb, 2) : num(za, 2);
      t.cells.area.textContent = pct;
      clear(t.cells.excel);
      var code = t.cells.excel.appendChild(el("code"));
      formula.split(",").forEach(function (part, i, all) {        // a long formula wraps after a comma first
        code.appendChild(document.createTextNode(part + (i < all.length - 1 ? "," : "")));
        if (i < all.length - 1) code.appendChild(el("wbr"));
      });
      say("With a mean of " + m + " and a standard deviation of " + s + ", " + pct +
        " of trips take " + words + ".");

      var slim = narrow();
      W = slim ? 360 : 540; X1 = W - 20;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      clear(svg);
      add(svg, "rect", { x: 0, y: 0, width: W, height: H, fill: "#ffffff" });
      function dens(x) { var z = (x - m) / s; return Math.exp(-z * z / 2) / (s * Math.sqrt(2 * Math.PI)); }
      function path(lo, hi) {
        var d = "", n = Math.max(1, Math.ceil((hi - lo) / 0.2));
        for (var i = 0; i <= n; i++) {
          var x = lo + (hi - lo) * i / n;
          d += (i ? "L" : "M") + sx(x).toFixed(2) + " " + sy(dens(x)).toFixed(2);
        }
        return d;
      }
      if (to > from) {
        add(svg, "path", { d: path(from, to) + "L" + sx(to) + " " + Y0 + "L" + sx(from) + " " + Y0 + "Z",
                           fill: "#8a3d00", "fill-opacity": 0.65, "class": "ne-shade" });
      }
      add(svg, "path", { d: path(XMIN, XMAX), fill: "none", stroke: "#1f6f8b", "stroke-width": 2.5 });
      (between ? [a, b] : [a]).forEach(function (v) { line(svg, sx(v), Y0, sx(v), sy(dens(v)), "#8a3d00", 2.5); });
      line(svg, sx(m), Y0, sx(m), Y1 - 8, "#8a1c4f", 2, "6 4");
      label(svg, sx(m) + 5, Y1 - 4, "mean " + m, "start", 15, "#8a1c4f", 700);
      label(svg, X1, 20, "Shaded: " + pct, "end", 17, "#8a3d00", 700);

      // axis in minutes
      line(svg, X0, Y0, X1, Y0, "#1f2933", 1.5);
      (slim ? [0, 20, 40, 60, 80] : [-10, 0, 10, 20, 30, 40, 50, 60, 70, 80, 90]).forEach(function (v) {
        line(svg, sx(v), Y0, sx(v), Y0 + 5, "#1f2933", 1);
        label(svg, sx(v), Y0 + 20, num(v, 0));
      });
      // marks at the mean plus and minus 1, 2, 3 SD (every mark is labeled only when there is room)
      var gap = sx(m + s) - sx(m);
      for (var k = -3; k <= 3; k++) {
        var x = m + k * s;
        if (k === 0 || x < XMIN || x > XMAX) continue;
        line(svg, sx(x), Y0 + 25, sx(x), Y0 + 34, "#8a1c4f", 2);
        if (gap >= 22 || Math.abs(k) === 2) {
          label(svg, sx(x), Y0 + 49, (k > 0 ? "+" + k : "\u2212" + (-k)), "middle", 14, "#8a1c4f");
        }
      }
      label(svg, W / 2, H - 6, slim ? "Minutes. Marks below: SDs from the mean" : "Trip time (minutes). Marks below: SDs from the mean", "middle", 14);
      svg.setAttribute("aria-label", "Bell curve of trip time in minutes, from minus 15 to 90. Mean " + m + ", standard deviation " + s +
        ". The shaded area is trips that take " + words + ": " + pct + ".");
    }

    function keepOrder(moved) {
      if (mode.input.value !== "between" || +v1.input.value <= +v2.input.value) return;
      if (moved === v2) v1.input.value = v2.input.value; else v2.input.value = v1.input.value;
    }
    [mean, sd, v1, v2].forEach(function (c) {
      c.input.addEventListener("input", function () { keepOrder(c); changed(); });
    });
    mode.input.addEventListener("change", function () { keepOrder(v1); changed(); });
    reset.addEventListener("click", function () {
      [mean, sd, mode, v1, v2].forEach(function (c) { c.input.value = c.start; });
      changed();
    });
    var wasNarrow = narrow();
    window.addEventListener("resize", function () {
      var now = narrow();
      if (now !== wasNarrow) { wasNarrow = now; update(); }
    });
    update();
  }

  function ready() {
    var roots = document.querySelectorAll(".normal-explorer");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
