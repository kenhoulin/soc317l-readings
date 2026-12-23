// Correlation explorer: five made-up friends on a scatterplot plus a sixth friend you can move.
// Shows how one point changes Pearson's r. Vanilla JS, no dependencies, no network.
// Usage: <div class="corr-explorer"></div> plus this script (defer).
(function () {
  "use strict";

  var SVGNS = "http://www.w3.org/2000/svg";
  // Five friends (made up): nights out last week, dollars spent over the weekend.
  var FIXED = [[0, 30], [1, 40], [2, 80], [3, 60], [4, 140]];
  var START = [5, 150];
  var XMIN = 0, XMAX = 7, XSTEP = 1;
  var YMIN = 0, YMAX = 400, YSTEP = 10;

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

  // Pearson's r from distances from the two means. Returns null when r is undefined
  // (every x the same, or every y the same).
  function pearson(points) {
    var n = points.length, i, mx = 0, my = 0;
    for (i = 0; i < n; i++) { mx += points[i][0]; my += points[i][1]; }
    mx /= n; my /= n;
    var sp = 0, ssx = 0, ssy = 0;
    for (i = 0; i < n; i++) {
      var dx = points[i][0] - mx, dy = points[i][1] - my;
      sp += dx * dy; ssx += dx * dx; ssy += dy * dy;
    }
    if (ssx === 0 || ssy === 0) return { r: null, mx: mx, my: my };
    return { r: sp / Math.sqrt(ssx * ssy), mx: mx, my: my };
  }

  function fmt(r) {
    if (r === null) return "undefined";
    var s = (Math.round(r * 100) / 100).toFixed(2);
    if (s === "-0.00") s = "0.00";
    return s.replace("-", "−");
  }

  // The course's rule of thumb (section 2 of the chapter), applied to r rounded to two decimals
  // and ignoring the sign: below 0.40 weak or none, 0.40 to 0.60 moderate, above 0.60 strong.
  function reading(r) {
    if (r === null) return "not defined";
    var a = Math.round(Math.abs(r) * 100) / 100;
    var dir = r > 0 ? "positive" : "negative";
    if (a < 0.4) return a === 0 ? "weak or none" : "weak " + dir + ", or none";
    return (a <= 0.6 ? "moderate" : "strong") + " " + dir;
  }

  function clamp(v, lo, hi, step) {
    v = Math.round(v / step) * step;
    return Math.min(hi, Math.max(lo, v));
  }

  function init(root) {
    while (root.firstChild) root.removeChild(root.firstChild);   // anything already in the div (a fallback message) goes
    root.classList.add("is-ready");                               // turns off the "needs JavaScript" message in the css
    var uid = "cx" + Math.floor(Math.random() * 1e6);
    // True on a phone-width page: the chart is then drawn narrower, with larger text.
    function narrow() { var w = root.clientWidth; return w > 0 && w < 480; }
    var W = 560, H = 380, X0 = 64, X1 = 540, Y0 = 322, Y1 = 56;   // the strip above Y1 holds r
    // The plotted range is a little wider than the allowed values, so no dot sits on an axis.
    var PX0 = XMIN - 0.4, PX1 = XMAX + 0.4, PY0 = YMIN - 20, PY1 = YMAX + 20;
    function sx(v) { return X0 + ((v - PX0) / (PX1 - PX0)) * (X1 - X0); }
    function sy(v) { return Y0 - ((v - PY0) / (PY1 - PY0)) * (Y0 - Y1); }

    var pos = START.slice();
    var counted = true;
    var base = pearson(FIXED);

    // Printed copy: this note is shown only in the PDF (see the CSS). The PDF tool sets
    // window.__PAGE_URL__ after the page has loaded, so the address is filled in when it arrives.
    var note = el("div", { "class": "print-widget-note" });
    note.appendChild(el("strong", null, "This section has an interactive chart."));
    note.appendChild(document.createTextNode(" Open it on the course reading site: "));
    var link = el("a", { "class": "print-url", href: "" });
    note.appendChild(link);
    function setUrl(u) { link.setAttribute("href", u); link.textContent = u; }
    setUrl(window.__PAGE_URL__ || window.location.href);
    try {
      var stored = window.__PAGE_URL__;
      Object.defineProperty(window, "__PAGE_URL__", {
        configurable: true,
        get: function () { return stored; },
        set: function (v) { stored = v; if (v) setUrl(v); }
      });
    } catch (e) { /* the note keeps the address of this page */ }

    // Controls
    var controls = el("div", { "class": "cx-controls" });
    function slider(label, id, min, max, step, value) {
      var f = el("div", { "class": "cx-field" });
      var lab = f.appendChild(el("label", { "for": id }, label + ": "));
      var s = el("input", { type: "range", id: id, min: String(min), max: String(max), step: String(step), value: String(value) });
      // The value beside the label, for the eye only: screen readers get it from aria-valuetext.
      s.readout = lab.appendChild(el("span", { "class": "cx-val", "aria-hidden": "true" }));
      f.appendChild(s);
      controls.appendChild(f);
      return s;
    }
    var sNights = slider("Sixth friend, nights out last week", uid + "-x", XMIN, XMAX, XSTEP, pos[0]);
    var sMoney = slider("Sixth friend, dollars spent over the weekend", uid + "-y", YMIN, YMAX, YSTEP, pos[1]);

    var buttons = el("div", { "class": "cx-buttons" });
    var bTrend = el("button", { type: "button", "class": "btn btn-outline-secondary" }, "On the pattern: 5 nights, $150");
    var bFar = el("button", { type: "button", "class": "btn btn-outline-secondary" }, "One huge night: 1 night, $400");
    var bHome = el("button", { type: "button", "class": "btn btn-outline-secondary" }, "Out all week, spent nothing: 7 nights, $0");
    buttons.appendChild(bTrend); buttons.appendChild(bFar); buttons.appendChild(bHome);

    var toggleWrap = el("div", { "class": "cx-toggle" });
    var toggle = el("input", { type: "checkbox", id: uid + "-on" });
    toggle.checked = true;
    toggleWrap.appendChild(toggle);
    toggleWrap.appendChild(el("label", { "for": uid + "-on" }, "Count the sixth friend in r"));

    // Chart
    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, role: "img", "class": "cx-svg" });

    // Results
    var table = el("table", { "class": "cx-table" });
    table.appendChild(el("caption", null, "Numbers for the chart (they update as you move the sixth friend)"));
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
    addRow("sixth", "The sixth friend");
    addRow("r5", "r for the five friends alone");
    addRow("r6", "r with the sixth friend counted");
    addRow("read", "In words (the r shown on the chart)");

    var desc = el("p", { "class": "cx-desc" });
    var status = el("div", { "class": "cx-status", role: "status", "aria-live": "polite" });

    root.appendChild(note);
    root.appendChild(controls);
    root.appendChild(buttons);
    root.appendChild(toggleWrap);
    root.appendChild(svg);
    root.appendChild(table);
    root.appendChild(desc);
    root.appendChild(status);

    var diamond = null;

    function draw(res) {
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      var t, i, slim = narrow(), fs = slim ? 15 : 13, fsTitle = slim ? 15 : 14, fsNote = slim ? 14 : 12;
      W = slim ? 360 : 560; X1 = W - 20;
      X0 = slim ? 72 : 64;                                    // room for the y title beside larger labels
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      svg.appendChild(svgEl("rect", { x: 0, y: 0, width: W, height: H, fill: "#ffffff" }));
      // axes
      svg.appendChild(svgEl("line", { x1: X0, x2: X1, y1: Y0, y2: Y0, stroke: "#1f2933", "stroke-width": 2 }));
      svg.appendChild(svgEl("line", { x1: X0, x2: X0, y1: Y0, y2: Y1, stroke: "#1f2933", "stroke-width": 2 }));
      for (t = XMIN; t <= XMAX; t += 1) {
        svg.appendChild(svgEl("line", { x1: sx(t), x2: sx(t), y1: Y0, y2: Y0 + 6, stroke: "#1f2933" }));
        svg.appendChild(svgEl("text", { x: sx(t), y: Y0 + 21, "text-anchor": "middle", "font-size": fs, fill: "#1f2933" }, String(t)));
      }
      for (t = YMIN; t <= YMAX; t += 100) {
        svg.appendChild(svgEl("line", { x1: X0 - 6, x2: X0, y1: sy(t), y2: sy(t), stroke: "#1f2933" }));
        svg.appendChild(svgEl("text", { x: X0 - 9, y: sy(t) + 4.5, "text-anchor": "end", "font-size": fs, fill: "#1f2933" }, "$" + t));
      }
      svg.appendChild(svgEl("text", { x: (X0 + X1) / 2, y: H - 14, "text-anchor": "middle", "font-size": fsTitle, fill: "#1f2933" }, "Nights out last week"));
      var yl = svgEl("text", { x: 16, y: (Y0 + Y1) / 2, "text-anchor": "middle", "font-size": fsTitle, fill: "#1f2933",
                               transform: "rotate(-90 16 " + ((Y0 + Y1) / 2) + ")" }, "Dollars spent over the weekend");
      svg.appendChild(yl);

      // the two means of the points that are counted (dashed lines)
      svg.appendChild(svgEl("line", { x1: sx(res.mx), x2: sx(res.mx), y1: Y0, y2: Y1, stroke: "#5b6770", "stroke-width": 1.5, "stroke-dasharray": "5 4" }));
      svg.appendChild(svgEl("line", { x1: X0, x2: X1, y1: sy(res.my), y2: sy(res.my), stroke: "#5b6770", "stroke-width": 1.5, "stroke-dasharray": "5 4" }));
      svg.appendChild(svgEl("text", { x: X1 - 2, y: sy(res.my) - 5, "text-anchor": "end", "font-size": fsNote, fill: "#414b54" }, "mean spending"));
      svg.appendChild(svgEl("text", { x: sx(res.mx) + 5, y: Y1 + 10, "text-anchor": "start", "font-size": fsNote, fill: "#414b54" }, "mean nights"));

      // r, large, above the plot at the right, where no dot can cover it
      var rl = svgEl("text", { x: X1 - 6, y: 28, "text-anchor": "end", "font-size": 20, "font-weight": 700, fill: "#1f2933" },
                     "r = " + fmt(res.r));
      svg.appendChild(rl);
      // five fixed friends
      for (i = 0; i < FIXED.length; i++) {
        svg.appendChild(svgEl("circle", { cx: sx(FIXED[i][0]), cy: sy(FIXED[i][1]), r: 7, fill: "#1f6f8b", stroke: "#ffffff", "stroke-width": 1.5 }));
      }
      // the sixth friend: a diamond you can drag (hollow when not counted)
      var cx = sx(pos[0]), cy = sy(pos[1]), s = 11;
      // An unseen disc around the diamond, so there is more to take hold of than the diamond itself.
      svg.appendChild(svgEl("circle", { cx: cx, cy: cy, r: 24, fill: "transparent", "class": "cx-grab" }));
      diamond = svgEl("polygon", {
        points: cx + "," + (cy - s) + " " + (cx + s) + "," + cy + " " + cx + "," + (cy + s) + " " + (cx - s) + "," + cy,
        fill: counted ? "#8a1c4f" : "#ffffff", stroke: counted ? "#ffffff" : "#8a1c4f", "stroke-width": counted ? 1.5 : 2.5,
        "class": "cx-diamond cx-grab"
      });
      svg.appendChild(diamond);
    }

    function current() {
      return counted ? FIXED.concat([pos]) : FIXED;
    }

    function update(announce) {
      var res = pearson(current());
      var withSixth = pearson(FIXED.concat([pos]));
      draw(res);
      sNights.value = String(pos[0]);
      sMoney.value = String(pos[1]);
      sNights.setAttribute("aria-valuetext", pos[0] + " nights out");
      sMoney.setAttribute("aria-valuetext", pos[1] + " dollars");
      sNights.readout.textContent = String(pos[0]);
      sMoney.readout.textContent = "$" + pos[1];
      cells.sixth.textContent = pos[0] + (pos[0] === 1 ? " night out, $" : " nights out, $") + pos[1] + (counted ? "" : " (not counted)");
      cells.r5.textContent = fmt(base.r);
      cells.r6.textContent = fmt(withSixth.r);
      cells.read.textContent = (counted ? "With the sixth friend" : "Five friends") + " (r = " + fmt(res.r) + "): " + reading(res.r);
      var text = "The sixth friend is at " + pos[0] + (pos[0] === 1 ? " night out and " : " nights out and ") + pos[1] + " dollars. " +
        "For the five friends alone, r is " + fmt(base.r) + ". With the sixth friend counted, r is " + fmt(withSixth.r) +
        " (" + reading(withSixth.r) + ")." + (counted ? "" : " The sixth friend is not counted right now, so the chart shows r = " + fmt(base.r) + ".");
      desc.textContent = text;
      svg.setAttribute("aria-label", "Scatterplot of nights out, from 0 to 7, against dollars spent over the weekend, from 0 to 400. " +
        "Five fixed dots at 0 nights and 30 dollars, 1 and 40, 2 and 80, 3 and 60, 4 and 140. " +
        "A movable diamond at " + pos[0] + " nights and " + pos[1] + " dollars. r shown on the chart is " + fmt(res.r) + ".");
      if (announce) status.textContent = text;
    }

    function setPos(x, y, announce) {
      pos = [clamp(x, XMIN, XMAX, XSTEP), clamp(y, YMIN, YMAX, YSTEP)];
      update(announce);
    }

    sNights.addEventListener("input", function () { setPos(parseFloat(sNights.value), pos[1], false); });
    sNights.addEventListener("change", function () { setPos(parseFloat(sNights.value), pos[1], true); });
    sMoney.addEventListener("input", function () { setPos(pos[0], parseFloat(sMoney.value), false); });
    sMoney.addEventListener("change", function () { setPos(pos[0], parseFloat(sMoney.value), true); });
    bTrend.addEventListener("click", function () { setPos(5, 150, true); });
    bFar.addEventListener("click", function () { setPos(1, 400, true); });
    bHome.addEventListener("click", function () { setPos(7, 0, true); });
    toggle.addEventListener("change", function () { counted = toggle.checked; update(true); });

    // Drag the diamond with a mouse, pen or finger, or click (tap) the chart to move it there. A drag starts only
    // on the diamond, and a tap moves it only when the finger lifts. So a thumb that lands on the chart while
    // scrolling the page still scrolls, and does not move the point. The sliders do the same job from the keyboard.
    var dragging = false, dragged = false;
    function fromPointer(ev) {
      var box = svg.getBoundingClientRect();
      if (!box.width || !box.height) return;
      var px = (ev.clientX - box.left) * (W / box.width);
      var py = (ev.clientY - box.top) * (H / box.height);
      var x = PX0 + ((px - X0) / (X1 - X0)) * (PX1 - PX0);
      var y = PY0 + ((Y0 - py) / (Y0 - Y1)) * (PY1 - PY0);
      setPos(x, y, false);
    }
    function onGrab(ev) {
      var t = ev.target;
      return !!(t && t.classList && t.classList.contains("cx-grab"));
    }
    // touch-action on a shape inside an SVG is not honored everywhere, so a finger that starts on the diamond
    // is kept from scrolling the page here. A finger that starts anywhere else still scrolls.
    svg.addEventListener("touchstart", function (ev) { if (onGrab(ev)) ev.preventDefault(); }, { passive: false });
    svg.addEventListener("pointerdown", function (ev) {
      dragged = false;                                  // a new press: forget any earlier drag
      if (!onGrab(ev)) return;
      dragging = true;
      if (svg.setPointerCapture) { try { svg.setPointerCapture(ev.pointerId); } catch (e) { /* ignore */ } }
      ev.preventDefault();
    });
    svg.addEventListener("pointermove", function (ev) { if (dragging) { dragged = true; fromPointer(ev); } });
    svg.addEventListener("pointerup", function () { if (dragging) { dragging = false; update(true); } });
    svg.addEventListener("pointercancel", function () { if (dragging) { dragging = false; dragged = false; update(true); } });
    svg.addEventListener("click", function (ev) {
      if (dragged) { dragged = false; return; }       // the click that ends a drag
      fromPointer(ev);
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
    var roots = document.querySelectorAll(".corr-explorer");
    for (var i = 0; i < roots.length; i++) init(roots[i]);
  }
  if (typeof document !== "undefined") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready);
    else ready();
  }
  // For tests outside a browser (for example with Deno).
  if (typeof globalThis !== "undefined") globalThis.__corrExplorer = { pearson: pearson, fmt: fmt, reading: reading, clamp: clamp, FIXED: FIXED };
})();
