// One-sample Z test explorer. Vanilla JS, no dependencies, no network, nothing stored.
// Usage: <div class="z-explorer"></div> plus this script (defer).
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
    var f = el("div", { "class": "ze-field" });
    var lab = el("label", { "for": id }, text);
    f.appendChild(lab);
    box.appendChild(f);
    return { wrap: f, label: lab };
  }

  // A slider. With typed = true it also gets a number box, so an exact value can be typed. Otherwise its value
  // is shown beside the label (hidden from screen readers, which hear the slider's own value).
  function slider(box, id, text, min, max, step, value, typed) {
    var f = field(box, id, text), out = null, num = null, note = null;
    var input = el("input", { type: "range", id: id, min: String(min), max: String(max), step: String(step), value: String(value) });
    input.value = String(value);
    var row = f.wrap.appendChild(el("div", { "class": "ze-row" }));
    row.appendChild(input);
    if (typed) {
      num = el("input", { type: "number", "class": "ze-num", id: id + "-box", min: String(min), max: String(max), step: String(step),
        value: String(value), inputmode: "decimal", "aria-label": text + ": type a value" });
      row.appendChild(num);
      note = f.wrap.appendChild(el("p", { "class": "ze-range", role: "status" }));
      var use = function (v) {
        v = Math.min(max, Math.max(min, min + Math.round((v - min) / step) * step));
        input.value = String(+v.toFixed(2));
        input.dispatchEvent(new Event("input", { bubbles: true }));
      };
      num.addEventListener("input", function () {
        var v = parseFloat(num.value);
        if (isNaN(v) || v < min || v > max) return;   // empty, partly typed, or out of range: wait
        use(v);
      });
      num.addEventListener("change", function () {
        var v = parseFloat(num.value);
        if (v < min || v > max) {
          use(v);
          note.textContent = "Allowed range: " + min + " to " + max + ".";
        }
        num.value = input.value;                      // shows the value actually used
      });
      input.addEventListener("input", function () { note.textContent = ""; });
    } else {
      f.label.appendChild(document.createTextNode(": "));
      out = f.label.appendChild(el("span", { "class": "ze-val", "aria-hidden": "true" }));
    }
    function show(s) {
      if (out) out.textContent = s;
      if (num && document.activeElement !== num) num.value = input.value;
    }
    return { input: input, show: show, num: num, note: note, label: f.label, wrap: f.wrap, start: String(value) };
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
    var table = el("table", { "class": "ze-table" });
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

  var SIZES = [10, 25, 50, 100, 150, 200, 250, 400, 500, 600, 800, 1000];

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "ze" + (++count) + "-" + Math.floor(Math.random() * 1e6);
    var W = 540, H = 300, X0 = 20, X1 = 520, Y0 = 250, Y1 = 92;
    function sx(v) { return X0 + (v + 4) / 8 * (X1 - X0); }
    function sy(z) { return Y0 - Math.exp(-z * z / 2) * (Y0 - Y1); }

    var controls = el("div", { "class": "ze-controls" });
    var nul = slider(controls, uid + "-mu", "Benchmark (null value, points)", 85, 95, 0.5, "90");
    var mean = slider(controls, uid + "-m", "Sample mean (points)", 85, 95, 0.1, "89.1", true);
    var sd = slider(controls, uid + "-s", "Sample SD (points)", 3, 15, 0.1, "7.2", true);
    var size = slider(controls, uid + "-n", "Sample size (n)", 0, SIZES.length - 1, 1, 6);
    var side = select(controls, uid + "-h", "Research hypothesis: the population mean is",
      [["two", "different from (two-tailed)"], ["less", "less than (one-tailed)"], ["greater", "greater than (one-tailed)"]], "two");
    var alpha = select(controls, uid + "-a", "Significance level (\u03b1)", [["0.05", "0.05"], ["0.01", "0.01"]], "0.05");
    var all = [nul, mean, sd, size, side, alpha];
    var reset = el("button", { type: "button", "class": "btn btn-outline-secondary ze-reset" }, "Reset");
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "class": "ze-svg" });
    var t = makeTable("One-sample Z test", [["se", "Standard error (points)"], ["z", "z"], ["p", "p-value"], ["dec", "Decision"]]);
    var small = el("p", { "class": "ze-note" },
      "With a small sample and an unknown population SD, use a t test (chapter 13).");
    var desc = el("p", { "class": "ze-desc" });
    // Announcements for screen readers: the sentence, once the reader's changes pause. Not shown.
    var status = el("div", { "class": "ze-status", role: "status" });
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
    [controls, reset, svg, t.table, small, desc, status].forEach(function (n) { root.appendChild(n); });

    function update() {
      var mu = +nul.input.value, m = +mean.input.value, s = +sd.input.value, n = SIZES[+size.input.value];
      var kind = side.input.value, a = +alpha.input.value;
      var se = s / Math.sqrt(n), z = (m - mu) / se;
      if (Math.abs(z) < 1e-9) z = 0;
      var az = Math.abs(z);
      var p = kind === "two" ? Math.min(1, 2 * ncdf(-az)) : kind === "less" ? ncdf(z) : ncdf(-z);
      var reject = p < a;
      // Three decimals. When p is below alpha but would round to alpha (0.0495 as "0.050"), more decimals are shown,
      // so the p-value on screen never contradicts the decision beside it.
      var digits = 3, pText = p.toFixed(digits);
      while (p < a && +pText >= a && digits < 8) pText = p.toFixed(++digits);
      if (p < 0.001) pText = "less than 0.001";
      var decision = reject ? "Reject the null" : "Fail to reject the null";

      nul.show(mu.toFixed(1));
      mean.show(m.toFixed(1));
      sd.show(s.toFixed(1));
      size.show(String(n));
      size.input.setAttribute("aria-valuetext", "n = " + n);

      t.cells.se.textContent = se.toFixed(3);
      t.cells.z.textContent = num(z, 2);
      t.cells.p.textContent = pText;
      t.cells.dec.textContent = decision;
      small.hidden = n >= 30;
      var words = { two: "different from", less: "less than", greater: "greater than" }[kind];
      say("Testing whether the mean is " + words + " " + mu.toFixed(1) + " points gives z = " + num(z, 2) +
        " and a p-value " + (p < 0.001 ? "of less than 0.001" : "of " + pText) + ", so you " +
        (reject ? "reject" : "fail to reject") + " the null at the " + alpha.input.value + " level.");

      var slim = narrow();
      W = slim ? 360 : 540; X1 = W - 20;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      clear(svg);
      add(svg, "rect", { x: 0, y: 0, width: W, height: H, fill: "#ffffff" });
      function path(from, to) {
        var out = "M" + sx(from) + " " + sy(from), k = Math.max(1, Math.ceil((to - from) / 0.04));
        for (var i = 1; i <= k; i++) { var v = from + (to - from) * i / k; out += "L" + sx(v).toFixed(2) + " " + sy(v).toFixed(2); }
        return out;
      }
      var regions = kind === "two" ? [[-4, -az], [az, 4]] : kind === "less" ? [[-4, z]] : [[z, 4]];
      regions.forEach(function (r) {
        var from = Math.max(-4, r[0]), to = Math.min(4, r[1]);
        if (to <= from) return;
        add(svg, "path", { d: path(from, to) + "L" + sx(to) + " " + Y0 + "L" + sx(from) + " " + Y0 + "Z",
                           fill: "#8a3d00", "fill-opacity": 0.65, "class": "ze-shade" });
      });
      add(svg, "path", { d: path(-4, 4), fill: "none", stroke: "#1f6f8b", "stroke-width": 2.5 });
      line(svg, X0, Y0, X1, Y0, "#1f2933", 1.5);
      for (var v = -4; v <= 4; v++) {
        line(svg, sx(v), Y0, sx(v), Y0 + 5, "#1f2933", 1);
        label(svg, sx(v), Y0 + 21, num(v, 0));
      }
      label(svg, W / 2, H - 8, "z (standard errors from the null value)");
      label(svg, X0, 22, "Shaded area = p-value: " + pText, "start", slim ? 15 : 17, "#8a3d00", 700);

      var off = az > 4, edge = Math.max(-4, Math.min(4, z)), x = sx(edge);
      line(svg, x, Y0, x, 66, "#8a1c4f", 2.5, "6 4");
      if (off) {
        var dir = z > 0 ? 1 : -1;
        line(svg, x - dir * 34, 66, x, 66, "#8a1c4f", 2.5);
        add(svg, "polygon", { points: (x + dir * 8) + ",66 " + (x - dir * 4) + ",59 " + (x - dir * 4) + ",73", fill: "#8a1c4f" });
      }
      var anchor = x < 80 ? "start" : x > W - 80 ? "end" : "middle";
      label(svg, x, 52, "z = " + num(z, 2), anchor, 16, "#8a1c4f", 700);

      svg.setAttribute("aria-label", "Standard normal curve from \u22124 to 4. z = " + num(z, 2) +
        (off ? ", beyond the edge of the chart" : "") + ". The shaded " + (kind === "two" ? "two tails" : "tail") +
        " give a p-value of " + pText + ".");
    }

    [nul, mean, sd, size].forEach(function (c) { c.input.addEventListener("input", changed); });
    side.input.addEventListener("change", changed);
    alpha.input.addEventListener("change", changed);
    reset.addEventListener("click", function () {
      all.forEach(function (c) { c.input.value = c.start; if (c.note) c.note.textContent = ""; });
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
    var roots = document.querySelectorAll(".z-explorer");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
  else ready();
})();
