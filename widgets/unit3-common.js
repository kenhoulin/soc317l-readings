// Shared helpers for the Unit 3 widgets. Vanilla JS, no dependencies, no network, nothing stored.
// Load this before any Unit 3 widget file, both with defer. Defines window.SOC317U3.
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  var count_ = 0;
  var INK = "#1f2933";

  // ---- DOM and SVG ----

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }

  function svgEl(tag, attrs, text) {
    var e = document.createElementNS(SVGNS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }

  function add(parent, tag, attrs, text) { return parent.appendChild(svgEl(tag, attrs, text)); }

  function line(parent, x1, y1, x2, y2, color, width, dash) {
    var a = { x1: x1, y1: y1, x2: x2, y2: y2, stroke: color, "stroke-width": width };
    if (dash) a["stroke-dasharray"] = dash;
    return add(parent, "line", a);
  }

  // Text with a white halo, so it stays readable where it crosses a line.
  function label(parent, x, y, text, anchor, size, color, weight) {
    return add(parent, "text", { x: x, y: y, "text-anchor": anchor || "middle", "font-size": size || 16,
      fill: color || INK, "font-weight": weight || 400, stroke: "#ffffff", "stroke-width": 3,
      "stroke-linejoin": "round", "paint-order": "stroke" }, text);
  }

  function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }

  // Empties the drawing and paints the white background.
  function blank(svg) {
    clear(svg);
    var box = svg.getAttribute("viewBox").split(" ");
    add(svg, "rect", { x: 0, y: 0, width: box[2], height: box[3], fill: "#ffffff" });
  }

  // Fixed decimals, with a real minus sign and no "minus zero".
  function num(x, d) {
    var s = x.toFixed(d);
    if (/^-0(\.0+)?$/.test(s)) s = s.slice(1);
    return s.replace("-", "\u2212");
  }

  // Three decimals. When p is below alpha but would round to alpha (0.0496 as "0.050"), more decimals are shown,
  // so the p-value on screen never contradicts the decision beside it.
  function pText(p, alpha) {
    if (p < 0.001) return "less than 0.001";
    var d = 3, s = p.toFixed(d);
    if (alpha !== undefined) while (p < alpha && +s >= alpha && d < 8) s = p.toFixed(++d);
    return s;
  }

  // Whole number with thousands separators.
  function count(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ","); }

  function decision(reject) { return reject ? "Reject the null" : "Fail to reject the null"; }

  // Controls, buttons, and layout for one widget.
  function panel(root) {
    clear(root);                       // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");    // turns off the "needs JavaScript" message in the css
    var uid = "u3-" + (++count_) + "-" + Math.floor(Math.random() * 1e6);
    var controls = el("div", { "class": "u3-controls" });
    var buttons = el("div", { "class": "u3-buttons" });
    var status = el("div", { "class": "u3-status", role: "status" });
    var all = [], desc = null, touched = false, timer = null;

    function field(id, text) {
      var wrap = el("div", { "class": "u3-field" });
      var lab = el("label", { "for": id }, text);
      wrap.appendChild(lab);
      controls.appendChild(wrap);
      return { wrap: wrap, label: lab };
    }

    function control(input, start) {
      var c = { input: input, start: start, value: function () { return +input.value; } };
      all.push(c);
      return c;
    }

    function decimals(step) { var t = String(step), i = t.indexOf("."); return i < 0 ? 0 : t.length - i - 1; }

    // A slider. One with more than 40 positions also gets a number box, so an exact value can be typed.
    // Otherwise the value is shown beside the label (hidden from screen readers, which get aria-valuetext).
    function range(name, text, min, max, step, value, plain) {
      var id = uid + "-" + name, f = field(id, text);
      var input = el("input", { type: "range", id: id, name: name, min: String(min), max: String(max), step: String(step), value: String(value) });
      input.value = String(value);
      var row = f.wrap.appendChild(el("div", { "class": "u3-row" }));
      row.appendChild(input);
      var c = control(input, String(value)), out = null, box = null;
      if (!plain && Math.round((max - min) / step) > 40) {
        box = el("input", { type: "number", "class": "u3-num", id: id + "-box", min: String(min), max: String(max), step: String(step),
          value: String(value), "aria-label": text + ": type a value" });
        if (min >= 0) box.setAttribute("inputmode", decimals(step) ? "decimal" : "numeric");
        row.appendChild(box);
        box.addEventListener("input", function () {
          var v = parseFloat(box.value);
          if (isNaN(v)) return;                       // empty or partly typed: wait
          var lo = +input.min, hi = +input.max, st = +input.step;
          v = Math.min(hi, Math.max(lo, lo + Math.round((v - lo) / st) * st));
          input.value = String(+v.toFixed(Math.max(decimals(st), decimals(lo))));
          input.dispatchEvent(new Event("input", { bubbles: true }));
        });
        box.addEventListener("change", function () { box.value = input.value; });   // shows the value actually used
        c.box = box;
      } else {
        f.label.appendChild(document.createTextNode(": "));
        out = f.label.appendChild(el("span", { "class": "u3-val", "aria-hidden": "true" }));
      }
      c.show = function (s) {
        if (out) out.textContent = s;
        input.setAttribute("aria-valuetext", s);
        if (box && document.activeElement !== box) box.value = input.value;
      };
      // Changes the step (and snaps the value to it).
      c.setStep = function (st) {
        if (+input.step === st) return;
        var v = Math.round(+input.value / st) * st;
        input.step = String(st);
        input.value = String(v);
        if (box) { box.step = String(st); box.value = input.value; }
      };
      return c;
    }

    var p = {
      uid: uid,
      controls: controls,
      buttons: buttons,
      slider: range,
      // A slider that steps through a list of allowed values.
      choices: function (name, text, list, value) {
        var c = range(name, text, 0, list.length - 1, 1, list.indexOf(value), true);
        c.value = function () { return list[+c.input.value]; };
        return c;
      },
      select: function (name, text, options, value) {
        var id = uid + "-" + name, f = field(id, text);
        var s = el("select", { id: id, name: name });
        options.forEach(function (o) { s.appendChild(el("option", { value: o[0] }, o[1])); });
        s.value = value;
        f.wrap.appendChild(s);
        var c = control(s, value);
        c.value = function () { return s.value; };
        return c;
      },
      checkbox: function (name, text) {
        var id = uid + "-" + name;
        var wrap = el("div", { "class": "u3-field u3-check" });
        var input = el("input", { type: "checkbox", id: id, name: name });
        wrap.appendChild(input);
        wrap.appendChild(el("label", { "for": id }, text));
        controls.appendChild(wrap);
        var c = control(input, false);
        c.value = function () { return input.checked; };
        return c;
      },
      button: function (text, kind, fn) {
        var b = el("button", { type: "button", "class": "btn " + (kind || "btn-primary") }, text);
        b.addEventListener("click", function (e) { touched = true; fn(e); });
        buttons.appendChild(b);
        return b;
      },
      // Restores every control to its starting value, then runs fn.
      reset: function (fn) {
        return p.button("Reset", "btn-outline-secondary u3-reset", function () {
          all.forEach(function (c) {
            if (c.input.type === "checkbox") c.input.checked = c.start;
            else c.input.value = c.start;
            if (c.box) c.box.value = c.start;
          });
          fn();
        });
      },
      onChange: function (c, fn) {
        var t = c.input.type;
        c.input.addEventListener(t === "range" ? "input" : "change", function (e) { touched = true; fn(e); });
      },
      svg: function (w, h) { return svgEl("svg", { viewBox: "0 0 " + w + " " + h, role: "img", "class": "u3-svg" }); },
      // True on a phone-width page: the widget then draws a narrower chart, so its text stays readable.
      narrow: function () { var w = root.clientWidth; return w > 0 && w < 480; },
      // Runs fn when the page crosses between the narrow and the wide layout.
      onResize: function (fn) {
        var was = p.narrow();
        window.addEventListener("resize", function () {
          var now = p.narrow();
          if (now !== was) { was = now; fn(); }
        });
      },
      table: function (caption, rows) {
        var table = el("table", { "class": "u3-table" });
        table.appendChild(el("caption", null, caption));
        var body = el("tbody"), cells = {}, trs = {};
        rows.forEach(function (r) {
          var tr = el("tr", { "data-row": r[0] });
          tr.appendChild(el("th", { scope: "row" }, r[1]));
          cells[r[0]] = tr.appendChild(el("td", { "data-cell": r[0] }));
          trs[r[0]] = body.appendChild(tr);
        });
        table.appendChild(body);
        return { table: table, cells: cells, rows: trs };
      },
      note: function (text) { return el("p", { "class": "u3-note" }, text); },
      text: function (cls, text) { return el("p", { "class": cls }, text); },
      // The sentence under the chart. Write to it with say().
      sentence: function () { desc = el("p", { "class": "u3-desc" }); return desc; },
      // Shows the sentence at once. After the reader has used a control, it is also announced to screen readers,
      // once, when the changes pause (more: extra words for the announcement only).
      say: function (text, more) {
        desc.textContent = text;
        if (!touched) return;
        clearTimeout(timer);
        timer = setTimeout(function () { status.textContent = more ? text + " " + more : text; }, 400);
      },
      mount: function (nodes) {
        nodes.forEach(function (n) { root.appendChild(n); });
        root.appendChild(status);
      }
    };
    return p;
  }

  function ready(selector, init) {
    function run() {
      var roots = document.querySelectorAll(selector);
      for (var i = 0; i < roots.length; i++) init(roots[i]);
    }
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run);
    else run();
  }

  // ---- Statistics ----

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

  // Standard normal quantile by bisection.
  function qnorm(p) {
    var lo = -10, hi = 10;
    for (var i = 0; i < 60; i++) {
      var m = (lo + hi) / 2;
      if (ncdf(m) < p) lo = m; else hi = m;
    }
    return (lo + hi) / 2;
  }

  // Log of the gamma function (Lanczos).
  function lgamma(x) {
    if (x < 0.5) return Math.log(Math.PI / Math.sin(Math.PI * x)) - lgamma(1 - x);
    var c = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61502916214059,
      12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
    x -= 1;
    var a = c[0], t = x + 7.5;
    for (var i = 1; i < 9; i++) a += c[i] / (x + i);
    return 0.5 * Math.log(2 * Math.PI) + (x + 0.5) * Math.log(t) - t + Math.log(a);
  }

  var TINY = 1e-300, EPS = 1e-15;

  // Continued fraction for the incomplete beta (modified Lentz).
  function betacf(a, b, x) {
    var qab = a + b, qap = a + 1, qam = a - 1, c = 1, d = 1 - qab * x / qap;
    if (Math.abs(d) < TINY) d = TINY;
    d = 1 / d;
    var h = d;
    for (var m = 1; m <= 10000; m++) {
      var m2 = 2 * m, del;
      var steps = [m * (b - m) * x / ((qam + m2) * (a + m2)), -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))];
      for (var i = 0; i < 2; i++) {
        d = 1 + steps[i] * d; if (Math.abs(d) < TINY) d = TINY;
        c = 1 + steps[i] / c; if (Math.abs(c) < TINY) c = TINY;
        d = 1 / d;
        del = d * c;
        h *= del;
      }
      if (Math.abs(del - 1) < EPS) break;
    }
    return h;
  }

  // Regularized incomplete beta I_x(a, b).
  function betai(a, b, x) {
    if (x <= 0) return 0;
    if (x >= 1) return 1;
    var front = Math.exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * Math.log(x) + b * Math.log(1 - x));
    return x < (a + 1) / (a + b + 2) ? front * betacf(a, b, x) / a : 1 - front * betacf(b, a, 1 - x) / b;
  }

  // Regularized upper incomplete gamma Q(a, x).
  function gammaq(a, x) {
    if (x <= 0) return 1;
    var front = Math.exp(-x + a * Math.log(x) - lgamma(a));
    if (x < a + 1) {
      var term = 1 / a, sum = term, ap = a;
      for (var i = 0; i < 10000; i++) {
        ap += 1; term *= x / ap; sum += term;
        if (Math.abs(term) < Math.abs(sum) * EPS) break;
      }
      return 1 - front * sum;
    }
    var b = x + 1 - a, c = 1 / TINY, d = 1 / b, h = d;
    for (var k = 1; k <= 10000; k++) {
      var an = -k * (k - a);
      b += 2;
      d = an * d + b; if (Math.abs(d) < TINY) d = TINY;
      c = b + an / c; if (Math.abs(c) < TINY) c = TINY;
      d = 1 / d;
      var del = d * c;
      h *= del;
      if (Math.abs(del - 1) < EPS) break;
    }
    return front * h;
  }

  function tcdf(t, df) {
    var tail = 0.5 * betai(df / 2, 0.5, df / (df + t * t));
    return t > 0 ? 1 - tail : tail;
  }

  function fsf(F, d1, d2) { return F <= 0 ? 1 : betai(d2 / 2, d1 / 2, d2 / (d2 + d1 * F)); }

  function chisf(x, df) { return gammaq(df / 2, x / 2); }

  // Positive critical t for a two-tailed test.
  function tcrit(alpha, df) {
    var lo = 0, hi = 2;
    while (2 * tcdf(-hi, df) > alpha) hi *= 2;
    for (var i = 0; i < 80; i++) {
      var m = (lo + hi) / 2;
      if (2 * tcdf(-m, df) > alpha) lo = m; else hi = m;
    }
    return (lo + hi) / 2;
  }

  // p-value for a t statistic; side is "two", "less", or "greater".
  function tp(t, df, side) {
    if (side === "less") return tcdf(t, df);
    if (side === "greater") return tcdf(-t, df);
    return Math.min(1, 2 * tcdf(-Math.abs(t), df));
  }

  // Seeded generator (mulberry32), so fixed pictures are the same on every visit.
  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // One standard normal draw from a uniform generator.
  function normal(random) {
    return Math.sqrt(-2 * Math.log(1 - random())) * Math.cos(2 * Math.PI * random());
  }

  function shuffle(a, random) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(random() * (i + 1)), t = a[i];
      a[i] = a[j]; a[j] = t;
    }
    return a;
  }

  // Rescale to mean exactly 0 and sample SD 1.
  function standardize(a) {
    var n = a.length, m = 0, ss = 0;
    a.forEach(function (v) { m += v / n; });
    a.forEach(function (v) { ss += (v - m) * (v - m); });
    var s = Math.sqrt(ss / (n - 1));
    return a.map(function (v) { return (v - m) / s; });
  }

  window.SOC317U3 = {
    el: el, svgEl: svgEl, add: add, line: line, label: label, clear: clear, blank: blank, num: num, pText: pText, count: count,
    decision: decision, panel: panel, ready: ready,
    ncdf: ncdf, qnorm: qnorm, lgamma: lgamma, betai: betai, tcdf: tcdf, tp: tp, fsf: fsf, chisf: chisf, tcrit: tcrit,
    rng: rng, normal: normal, shuffle: shuffle, standardize: standardize
  };
})();
