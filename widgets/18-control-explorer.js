// Statistical control explorer (60 simulated neighborhoods). Needs unit3-common.js. No network, nothing stored.
// Usage: <div class="u3-widget control-explorer"></div> plus the two scripts (defer).
(function () {
  "use strict";
  var U = window.SOC317U3;
  if (!U) return;   // unit3-common.js did not load: the css shows the fallback message

  // Within each income group: heat deviations (mean 0, SD 2) and residuals (mean 0, SD 1) uncorrelated with them.
  function fixedPoints() {
    var points = [];
    [1, 2, 3].forEach(function (income) {
      var random = U.rng(1800 + income), d = [], e = [], i;
      for (i = 0; i < 20; i++) { d.push(U.normal(random)); e.push(U.normal(random)); }
      d = U.standardize(d);
      e = U.standardize(e);
      var b = 0;
      for (i = 0; i < 20; i++) b += d[i] * e[i] / 19;
      e = U.standardize(e.map(function (v, k) { return v - b * d[k]; }));
      for (i = 0; i < 20; i++) points.push({ income: income, d: 2 * d[i], e: e[i] });
    });
    return points;
  }

  // Least squares slopes for y on x alone, and for y on x and income.
  function regress(pts) {
    var n = pts.length, mx = 0, mc = 0, my = 0, sxx = 0, scc = 0, sxc = 0, sxy = 0, scy = 0;
    pts.forEach(function (p) { mx += p.x / n; mc += p.income / n; my += p.y / n; });
    pts.forEach(function (p) {
      var x = p.x - mx, c = p.income - mc, y = p.y - my;
      sxx += x * x; scc += c * c; sxc += x * c; sxy += x * y; scy += c * y;
    });
    var det = sxx * scc - sxc * sxc;
    var bx = (sxy * scc - scy * sxc) / det, bc = (scy * sxx - sxy * sxc) / det;
    return { simple: sxy / sxx, simpleA: my - sxy / sxx * mx, bx: bx, bc: bc, a: my - bx * mx - bc * mc };
  }

  // The same marks as the figure in section 4: lowest third of incomes diamonds, middle third triangles, highest third circles.
  var GROUPS = [
    { name: "Lowest third", short: "Lowest", color: "#8a3d00", shape: "diamond" },
    { name: "Middle third", short: "Middle", color: "#4a5560", shape: "triangle" },
    { name: "Highest third", short: "Highest", color: "#1f6f8b", shape: "circle" }
  ];

  function marker(svg, shape, x, y, color) {
    var a = { fill: color, "fill-opacity": 0.8, "class": "u3-mark u3-" + shape };
    if (shape === "circle") { a.cx = x; a.cy = y; a.r = 5; return U.add(svg, "circle", a); }
    if (shape === "diamond") a.points = x + "," + (y - 6.5) + " " + (x + 6) + "," + y + " " + x + "," + (y + 6.5) + " " + (x - 6) + "," + y;
    else a.points = x + "," + (y - 6.5) + " " + (x - 6) + "," + (y + 4.5) + " " + (x + 6) + "," + (y + 4.5);
    return U.add(svg, "polygon", a);
  }

  U.ready(".control-explorer", function (root) {
    var P = U.panel(root), num = U.num;
    var W = 540, H = 470, X0 = 62, X1 = 522, Y0 = 416, Y1 = 102, XLO = 106, XHI = 130, YLO = 68, YHI = 92;
    function sx(v) { return X0 + (v - XLO) / (XHI - XLO) * (X1 - X0); }
    function sy(v) { return Y0 - (v - YLO) / (YHI - YLO) * (Y0 - Y1); }
    var base = fixedPoints();

    var hc = P.slider("h", "Heat gap between income groups (degrees)", 0, 5, 0.5, 3);
    var ic = P.slider("i", "Income's own effect (years per step)", 0, 4, 0.5, 2);
    var bc = P.slider("b", "Heat's own effect (years per degree)", -0.6, 0, 0.1, 0);
    var show = P.select("lines", "Lines to show", [["both", "Both"], ["overall", "Overall only"], ["within", "Within groups only"]], "both");
    P.reset(update);
    var svg = P.svg(W, H);
    var KEY = "60 simulated neighborhoods, in thirds by income: lowest (diamonds), middle (triangles), highest (circles). ";
    var OVERALL = "Thick dashed line: all neighborhoods, ignoring income.";
    var WITHIN = "Thin solid lines: neighborhoods compared within the same income group.";
    var key = P.text("u3-key", KEY);
    var t = P.table("Slope of life expectancy on heat (years per degree)", [["simple", "When income is ignored"],
      ["controlled", "When income is taken into account"], ["diff", "Difference (ignored minus taken into account)"]]);
    var desc = P.sentence();
    P.mount([P.controls, P.buttons, svg, key, t.table, desc]);

    function update() {
      var h = hc.value(), own = ic.value(), b = bc.value(), lines = show.value();
      var pts = base.map(function (p) {
        var x = 118 + h * (2 - p.income) + p.d;
        return { income: p.income, x: x, y: 80 + own * (p.income - 2) + b * (x - 118) + p.e };
      });
      var fit = regress(pts);
      var visible = lines === "overall" ? OVERALL : lines === "within" ? WITHIN : OVERALL + " " + WITHIN;
      key.textContent = KEY + visible;

      hc.show(h.toFixed(1)); ic.show(own.toFixed(1)); bc.show(num(b, 1));
      t.cells.simple.textContent = num(fit.simple, 3);
      t.cells.controlled.textContent = num(fit.bx, 3);
      t.cells.diff.textContent = num(fit.simple - fit.bx, 3);
      P.say("Ignoring income, each extra degree of heat goes with a change of " + num(fit.simple, 3) +
        " years of life expectancy. Comparing neighborhoods in the same income group, the change is " + num(fit.bx, 3) + " years per degree.", visible);

      // On a phone the chart is drawn narrower, so the same text is larger on the screen.
      var narrow = P.narrow();
      W = narrow ? 360 : 540; X1 = W - 18;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      U.blank(svg);
      for (var v = YLO; v <= YHI; v += 4) {
        U.line(svg, X0 - 5, sy(v), X0, sy(v), "#1f2933", 1);
        U.label(svg, X0 - 9, sy(v) + 5, String(v), "end");
      }
      for (var x = XLO + 2; x <= XHI; x += 4) {
        U.line(svg, sx(x), Y0, sx(x), Y0 + 5, "#1f2933", 1);
        U.label(svg, sx(x), Y0 + 22, String(x));
      }
      U.line(svg, X0, Y0, X1, Y0, "#1f2933", 1.5);
      U.line(svg, X0, Y0, X0, Y1, "#1f2933", 1.5);
      U.label(svg, (X0 + X1) / 2, H - 10, "Neighborhood heat (degrees)");
      U.label(svg, 18, (Y0 + Y1) / 2, "Life expectancy (years)").setAttribute("transform", "rotate(-90 18 " + (Y0 + Y1) / 2 + ")");

      pts.forEach(function (p) { marker(svg, GROUPS[p.income - 1].shape, +sx(p.x).toFixed(2), +sy(p.y).toFixed(2), GROUPS[p.income - 1].color); });

      function extent(list) {
        var xs = list.map(function (p) { return p.x; });
        return [Math.min.apply(null, xs), Math.max.apply(null, xs)];
      }
      if (lines !== "overall") {
        GROUPS.forEach(function (g, j) {
          var r = extent(pts.filter(function (p) { return p.income === j + 1; }));
          var at = function (v) { return fit.a + fit.bc * (j + 1) + fit.bx * v; };
          U.line(svg, sx(r[0]), sy(at(r[0])), sx(r[1]), sy(at(r[1])), g.color, 2.5).setAttribute("class", "u3-within");
        });
      }
      if (lines !== "within") {
        var all = extent(pts);
        U.line(svg, sx(all[0]), sy(fit.simpleA + fit.simple * all[0]), sx(all[1]), sy(fit.simpleA + fit.simple * all[1]),
          "#1f2933", 5, "12 7").setAttribute("class", "u3-overall");
      }

      // Legend above the plot.
      if (!narrow) U.label(svg, 24, 22, "Income:", "start", 16, "#1f2933", 700);
      (narrow ? [[0, 24, 22], [1, 130, 22], [2, 236, 22]] : [[0, 104, 22], [1, 254, 22], [2, 404, 22]]).forEach(function (l) {
        marker(svg, GROUPS[l[0]].shape, l[1], l[2] - 5, GROUPS[l[0]].color);
        U.label(svg, l[1] + 12, l[2], narrow ? GROUPS[l[0]].short : GROUPS[l[0]].name, "start", 16, GROUPS[l[0]].color, 700);
      });
      if (lines !== "within") {
        U.line(svg, 24, 50, 68, 50, "#1f2933", 5, "12 7");
        U.label(svg, 76, 55, "Income ignored: " + num(fit.simple, 3), "start");
      }
      if (lines !== "overall") {
        U.line(svg, 24, 76, 68, 76, "#1f2933", 2.5);
        U.label(svg, 76, 81, "Within income groups: " + num(fit.bx, 3), "start");
      }

      svg.setAttribute("aria-label", "Scatterplot of heat and life expectancy in 60 neighborhoods: lowest third of incomes diamonds, middle third triangles, highest third circles. " +
        (lines !== "within" ? "Slope ignoring income: " + num(fit.simple, 3) + " years per degree. " : "") +
        (lines !== "overall" ? "Slope within income groups: " + num(fit.bx, 3) + " years per degree. " : "") + visible);
    }

    [hc, ic, bc, show].forEach(function (c) { P.onChange(c, update); });
    P.onResize(update);
    update();
  });
})();
