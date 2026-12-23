// Error explorer: Type I and Type II errors. Vanilla JS, no dependencies, no network, nothing stored.
// Usage: <div class="error-explorer"></div> plus this script (defer).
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

  function field(box, id, text) {
    var f = el("div", { "class": "ee-field" });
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
    var row = f.wrap.appendChild(el("div", { "class": "ee-row" }));
    row.appendChild(input);
    if (typed) {
      num = el("input", { type: "number", "class": "ee-num", id: id + "-box", min: String(min), max: String(max), step: String(step),
        value: String(value), inputmode: "decimal", "aria-label": text + ": type a value" });
      row.appendChild(num);
      num.addEventListener("input", function () {
        var v = parseFloat(num.value);
        if (isNaN(v)) return;                         // empty or partly typed: wait
        v = Math.min(max, Math.max(min, min + Math.round((v - min) / step) * step));
        input.value = String(+v.toFixed(2));
        input.dispatchEvent(new Event("input", { bubbles: true }));
      });
      num.addEventListener("change", function () { num.value = input.value; });   // shows the value actually used
    } else {
      f.label.appendChild(document.createTextNode(": "));
      out = f.label.appendChild(el("span", { "class": "ee-val", "aria-hidden": "true" }));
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
    var table = el("table", { "class": "ee-table" });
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

  var ZCRIT = { "0.10": 1.6448536269514722, "0.05": 1.959963984540054, "0.01": 2.5758293035489004, "0.001": 3.2905267314919255 };
  var MU0 = 90, SIGMA = 8, XMIN = 76, XMAX = 98;

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "ee" + (++count) + "-" + Math.floor(Math.random() * 1e6);
    var W = 540, H = 446, X0 = 20, X1 = 520;
    function sx(v) { return X0 + (v - XMIN) / (XMAX - XMIN) * (X1 - X0); }

    var intro = el("p", { "class": "ee-intro" },
      "You are testing whether the average inspection score of restaurants across Austin differs from 90 points. Suppose the population SD is 8 points.");
    var controls = el("div", { "class": "ee-controls" });
    var alpha = select(controls, uid + "-a", "Significance level (\u03b1)",
      [["0.10", "0.10"], ["0.05", "0.05"], ["0.01", "0.01"], ["0.001", "0.001"]], "0.05");
    var diff = slider(controls, uid + "-d", "True difference from 90 points", 0, 6, 0.5, 2);
    var size = slider(controls, uid + "-n", "Sample size (n)", 20, 400, 10, 100);
    var reset = el("button", { type: "button", "class": "btn btn-outline-secondary ee-reset" }, "Reset");
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "class": "ee-svg" });
    var t = makeTable("The two kinds of error", [
      ["se", "Standard error (points)"], ["cut", "Cutoffs for the sample mean (points)"],
      ["one", "Chance of Type I error if the null is true"],
      ["two", "Chance of Type II error if the true difference is as set"],
      ["power", "Chance of catching the difference"]]);
    var twoHead = t.cells.two.parentNode.firstChild;
    var desc = el("p", { "class": "ee-desc" });
    // Announcements for screen readers: the sentence, once the reader's changes pause. Not shown.
    var status = el("div", { "class": "ee-status", role: "status" });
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
    [intro, controls, reset, svg, t.table, desc, status].forEach(function (n) { root.appendChild(n); });

    function pattern(defs, id, color, angle) {
      var p = add(defs, "pattern", { id: id, width: 6, height: 6, patternUnits: "userSpaceOnUse", patternTransform: "rotate(" + angle + ")" });
      add(p, "rect", { x: 0, y: 0, width: 6, height: 6, fill: color, "fill-opacity": 0.22 });
      add(p, "rect", { x: 0, y: 0, width: 2.5, height: 6, fill: color });
    }

    function update() {
      var a = alpha.input.value, d = +diff.input.value, n = +size.input.value;
      var se = SIGMA / Math.sqrt(n), mu = MU0 - d;
      var lo = MU0 - ZCRIT[a] * se, hi = MU0 + ZCRIT[a] * se;
      var beta = ncdf((hi - mu) / se) - ncdf((lo - mu) / se);
      var aPct = String(+(100 * a).toFixed(1)) + "%";
      var pct1 = function (v) { return v < 0.05 ? "less than 0.1%" : v > 99.95 ? "more than 99.9%" : v.toFixed(1) + "%"; };
      var bPct = pct1(100 * beta), pPct = pct1(100 * (1 - beta));
      var muText = String(+mu.toFixed(2));
      var pts = d + (d === 1 ? " point" : " points");

      diff.show(pts);
      size.show(String(n));
      diff.input.setAttribute("aria-valuetext", pts);

      t.cells.se.textContent = se.toFixed(2);
      t.cells.cut.textContent = lo.toFixed(2) + " and " + hi.toFixed(2);
      t.cells.one.textContent = aPct;
      twoHead.textContent = d === 0 ? "Chance of Type II error" :
        "Chance of Type II error if the true difference is " + pts;
      t.cells.two.textContent = d === 0 ? "Impossible: the null is true" : bPct;
      t.cells.power.textContent = d === 0 ? "No difference to catch" : pPct;
      say(d === 0
        ? "The null is true, so a Type II error is impossible, and you still have a " + aPct + " chance of a Type I error."
        : "If the null is true you have a " + aPct + " chance of a Type I error; if the true difference is " + pts +
          ", you have a " + bPct + " chance of a Type II error and a " + pPct + " chance of catching it.");

      // On a phone the chart is drawn narrower, with shorter labels, so the same text is larger on the screen.
      var slim = narrow();
      W = slim ? 360 : 540; X1 = W - 20;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      clear(svg);
      add(svg, "rect", { x: 0, y: 0, width: W, height: H, fill: "#ffffff" });
      var defs = add(svg, "defs", {});
      pattern(defs, uid + "-h1", "#8a3d00", 45);
      pattern(defs, uid + "-h2", "#1f6f8b", -45);

      var peak = 1 / (se * Math.sqrt(2 * Math.PI));
      function panel(center, base, top, shades, fillId, color) {
        function pt(x) {
          var z = (x - center) / se;
          return sx(x).toFixed(2) + " " + (base - Math.exp(-z * z / 2) * (base - top)).toFixed(2);
        }
        function path(from, to) {
          var out = "M" + pt(from), k = Math.max(1, Math.ceil((to - from) / 0.032));
          for (var i = 1; i <= k; i++) out += "L" + pt(from + (to - from) * i / k);
          return out;
        }
        shades.forEach(function (r) {
          var from = Math.max(XMIN, r[0]), to = Math.min(XMAX, r[1]);
          if (to <= from) return;
          add(svg, "path", { d: path(from, to) + "L" + sx(to) + " " + base + "L" + sx(from) + " " + base + "Z",
                             fill: "url(#" + fillId + ")", "class": "ee-shade" });
        });
        add(svg, "path", { d: path(XMIN, XMAX), fill: "none", stroke: color, "stroke-width": 2.5 });
        line(svg, X0, base, X1, base, "#1f2933", 1.5);
      }
      label(svg, X0, 18, "If the null is true (true mean 90)", "start", 16, "#1f2933", 700);
      label(svg, X0, 232, d === 0 ? (slim ? "True difference 0 (true mean 90)" : "If the true difference is 0 (true mean 90)") : "If the true mean is " + muText, "start", 16, "#1f2933", 700);
      panel(MU0, 200, 68, [[XMIN, lo], [hi, XMAX]], uid + "-h1", "#1f2933");
      panel(mu, 394, 262, d === 0 ? [] : [[lo, hi]], uid + "-h2", "#1f2933");

      [lo, hi].forEach(function (cut) {          // the gap leaves room for the lower title
        line(svg, sx(cut), 46, sx(cut), 212, "#8a1c4f", 2, "6 4");
        line(svg, sx(cut), 242, sx(cut), 394, "#8a1c4f", 2, "6 4");
      });
      label(svg, sx(lo) - 4, 42, (slim ? "" : "cutoff ") + lo.toFixed(2), "end", 15, "#8a1c4f");
      var right = (slim ? "" : "cutoff ") + hi.toFixed(2);
      var fits = sx(hi) + 4 + 8.3 * right.length <= W - 2;          // near the right edge, end the label there
      label(svg, fits ? sx(hi) + 4 : W - 2, 42, right, fits ? "start" : "end", 15, "#8a1c4f");

      label(svg, X0, 74, slim ? "Type I: \u03b1" : "Type I error: \u03b1", "start", 16, "#8a3d00", 700);
      label(svg, X0, 94, "(both tails)", "start", 15, "#8a3d00");
      // On a phone the lower labels move to the left when the lower curve sits toward the right.
      var left = slim && mu > 87, lx = left ? X0 : X1, side = left ? "start" : "end";
      if (d === 0) {
        label(svg, lx, 268, "The null is true:", side, 15, "#1f2933", 700);
        label(svg, lx, 288, "no Type II error", side, 15, "#1f2933", 700);
      } else {
        label(svg, lx, 268, slim ? "Type II: \u03b2" : "Type II error: \u03b2", side, 16, "#1f6f8b", 700);
        label(svg, lx, 288, "(between cutoffs)", side, 15, "#1f6f8b");
      }
      Array.prototype.forEach.call(svg.querySelectorAll("text"), function (node) {
        node.setAttribute("stroke", "#ffffff");
        node.setAttribute("stroke-width", "6");
        node.setAttribute("paint-order", "stroke");
      });
      [78, 82, 86, 90, 94, 98].forEach(function (v) {
        line(svg, sx(v), 394, sx(v), 399, "#1f2933", 1);
        label(svg, sx(v), 415, String(v), v === XMIN ? "start" : v === XMAX ? "end" : "middle");
      });
      label(svg, W / 2, 438, "Sample mean (inspection score, points)", "middle", 15);

      svg.setAttribute("aria-label", "Two sampling distributions of the sample mean, from 76 to 98 points. Cutoffs at " +
        lo.toFixed(2) + " and " + hi.toFixed(2) + " points. Top, null true: tails beyond the cutoffs shaded, " + aPct + ". " +
        (d === 0 ? "Bottom: the null is true, so no Type II error, nothing shaded."
                 : "Bottom, true mean " + muText + ": area between the cutoffs shaded, " + bPct + "."));
    }

    [diff, size].forEach(function (c) { c.input.addEventListener("input", changed); });
    alpha.input.addEventListener("change", changed);
    reset.addEventListener("click", function () {
      [alpha, diff, size].forEach(function (c) { c.input.value = c.start; });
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
    var roots = document.querySelectorAll(".error-explorer");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
