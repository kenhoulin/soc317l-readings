// Fit-the-line widget (least squares). Needs unit3-common.js. No network, nothing stored.
// Usage: <div class="u3-widget line-fitter"></div> plus the two scripts (defer).
(function () {
  "use strict";
  var U = window.SOC317U3;
  if (!U) return;   // unit3-common.js did not load: the css shows the fallback message
  var DATA = [[0, 30], [1, 40], [2, 80], [3, 60], [4, 140]];
  var BEST = { a: 22, b: 24 };

  function sse(a, b) {
    return DATA.reduce(function (s, d) { var r = d[1] - (a + b * d[0]); return s + r * r; }, 0);
  }

  function equation(a, b) {
    return "dollars = " + U.num(a, 0) + (b < 0 ? " \u2212 " : " + ") + Math.abs(b) + " \u00d7 nights";
  }

  U.ready(".line-fitter", function (root) {
    var P = U.panel(root), num = U.num, count = U.count;
    var W = 540, H = 420, X0 = 62, X1 = 522, Y0 = 366, Y1 = 22, XLO = -0.4, XHI = 4.4, YLO = 0, YHI = 180;
    function sx(v) { return X0 + (v - XLO) / (XHI - XLO) * (X1 - X0); }
    function sy(v) { return Y0 - (v - YLO) / (YHI - YLO) * (Y0 - Y1); }
    var best = false;

    var ic = P.slider("a", "Intercept (dollars)", -20, 120, 1, 70);
    var sc = P.slider("b", "Slope (dollars per night out)", -20, 60, 1, 0);
    var squares = P.checkbox("squares", "Show squares");
    // A toggle: pressed while the best line is on the chart.
    var bestButton = P.button("Show the best line", "btn-primary u3-best", function () { best = !best; update(); });
    P.reset(function () { best = false; update(); });
    var svg = P.svg(W, H);
    var key = P.text("u3-key", "Dots: five friends. Solid blue line: your line. Dashed orange vertical segments: residuals (actual minus predicted). Dashed green line: the best line.");
    var t = P.table("Sum of squared residuals", [["eq", "Your equation"], ["sse", "Sum of squared residuals for your line"],
      ["min", "Smallest possible sum of squared residuals"]]);
    var desc = P.sentence();
    P.mount([P.controls, P.buttons, svg, key, t.table, desc]);

    function update() {
      var a = ic.value(), b = sc.value(), total = sse(a, b), min = sse(BEST.a, BEST.b);

      ic.show(num(a, 0)); sc.show(num(b, 0));
      bestButton.textContent = best ? "Hide the best line" : "Show the best line";
      t.cells.eq.textContent = equation(a, b);
      t.cells.sse.textContent = count(total);
      t.cells.min.textContent = best ? count(min) + " (" + equation(BEST.a, BEST.b) + ")" : "press Show the best line";
      P.say("Your line, " + equation(a, b) + ", has a sum of squared residuals of " + count(total) + "." +
        (best ? (total === min ? " That is the smallest possible: your line is the best line."
          : " The best line has " + count(min) + ", which is " + count(total - min) + " less than yours.") : ""));

      // On a phone the chart is drawn narrower, so the same text is larger on the screen.
      W = P.narrow() ? 360 : 540; X1 = W - 18;
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      U.blank(svg);
      // The y axis stretches, in steps of 30, to hold both ends of your line.
      var ends = [a + b * XLO, a + b * XHI];
      YLO = Math.min(0, Math.floor(Math.min.apply(null, ends) / 30) * 30);
      YHI = Math.max(180, Math.ceil(Math.max.apply(null, ends) / 30) * 30);
      var step = YHI - YLO > 360 ? 60 : 30;
      var defs = U.add(svg, "defs", {});
      var clip = U.add(defs, "clipPath", { id: P.uid + "-clip" });
      U.add(clip, "rect", { x: X0, y: Y1, width: X1 - X0, height: Y0 - Y1 });
      var plot = U.add(svg, "g", { "clip-path": "url(#" + P.uid + "-clip)" });

      for (var v = Math.ceil(YLO / step) * step; v <= YHI; v += step) {
        U.line(svg, X0 - 5, sy(v), X0, sy(v), "#1f2933", 1);
        U.label(svg, X0 - 9, sy(v) + 5, num(v, 0), "end");
      }
      for (var x = 0; x <= 4; x++) {
        U.line(svg, sx(x), Y0, sx(x), Y0 + 5, "#1f2933", 1);
        U.label(svg, sx(x), Y0 + 22, String(x));
      }
      U.line(svg, X0, Y0, X1, Y0, "#1f2933", 1.5);
      U.line(svg, X0, Y0, X0, Y1, "#1f2933", 1.5);
      U.label(svg, (X0 + X1) / 2, H - 10, "Nights out");
      U.label(svg, 18, (Y0 + Y1) / 2, "Dollars spent").setAttribute("transform", "rotate(-90 18 " + (Y0 + Y1) / 2 + ")");

      if (squares.value()) {
        DATA.forEach(function (d) {
          var y = sy(d[1]), yhat = sy(a + b * d[0]), side = Math.abs(y - yhat);
          if (side < 0.5) return;
          U.add(plot, "rect", { x: d[0] === 4 ? sx(d[0]) - side : sx(d[0]), y: Math.min(y, yhat), width: side, height: side,
            fill: "#8a3d00", "fill-opacity": 0.14, stroke: "#8a3d00", "stroke-width": 1.5, "class": "u3-square" });
        });
      }
      function fit(a0, b0, color, dash) {
        U.line(plot, sx(XLO), sy(a0 + b0 * XLO), sx(XHI), sy(a0 + b0 * XHI), color, 3, dash);
      }
      fit(a, b, "#1f6f8b");
      if (best) fit(BEST.a, BEST.b, "#1b6e3a", "12 6");
      DATA.forEach(function (d) {
        U.line(plot, sx(d[0]), sy(d[1]), sx(d[0]), sy(a + b * d[0]), "#8a3d00", 3.5, "7 4");
        U.add(svg, "circle", { cx: sx(d[0]), cy: sy(d[1]), r: 6.5, fill: "#1f2933" });
      });
      var prev = null;
      DATA.forEach(function (d) {
        var res = d[1] - (a + b * d[0]), left = d[0] === 4;
        var mid = Math.max(Y1 + 14, Math.min(Y0 - 8, (sy(d[1]) + sy(a + b * d[0])) / 2 + 5));
        if (Math.abs(res) < 14) mid = sy(d[1]) + (res < 0 ? 23 : -11);   // beyond the dot, clear of your line
        // The labels for 3 and 4 nights face each other; keep them on separate rows.
        if (left && Math.abs(mid - prev) < 20) mid = prev + (prev < (Y0 + Y1) / 2 ? 20 : -20);
        prev = mid;
        U.label(svg, sx(d[0]) + (left ? -8 : 8), mid, num(res, 0), left ? "end" : "start", 17, "#8a3d00", 700);
      });
      if (best) U.label(svg, X0 + 10, Y1 + 16, "Dashed green: best line", "start", 16, "#1b6e3a", 700);

      svg.setAttribute("aria-label", "Scatterplot of nights out and dollars spent for five friends, with your line " + equation(a, b) +
        ". Residuals: " + DATA.map(function (d) { return num(d[1] - (a + b * d[0]), 0); }).join(", ") + "." +
        (squares.value() ? " Squares are drawn on the residuals." : "") + (best ? " The best line is shown dashed." : ""));
    }

    [ic, sc, squares].forEach(function (c) { P.onChange(c, update); });
    P.onResize(update);
    update();
  });
})();
