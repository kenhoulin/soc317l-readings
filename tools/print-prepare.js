// Run by tools/make_pdfs.py inside headless Chrome, after the page has loaded and before it is
// printed to PDF. Only the browser copy changes; the page in _site is never touched.
//  1. Each interactive widget gets a printed note with the page URL.
//  2. Each check-yourself item is numbered, and all answers with explanations are collected
//     under "Answers to Check yourself" at the end of the document. Radio buttons and answer
//     fields become plain text (a form control in a PDF is an object with no name).
//  3. Links to other pages of the site point at the public site, not at a file on the build machine.
(function (pageUrl) {
  "use strict";
  var main = document.querySelector("main.content") || document.body;

  // 0. PDFs are always the light paper theme at standard print size.
  document.documentElement.removeAttribute("data-reading-surface");
  document.documentElement.removeAttribute("data-reading-size");
  if (document.body.classList.contains("quarto-dark") && typeof window.quartoToggleColorScheme === "function") {
    window.quartoToggleColorScheme();
  }

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
  }

  // 1. Widgets
  var widgets = document.querySelectorAll(".outlier-explorer, .ch05-axis, .sampling-sim, .hyp-sorter, .normal-explorer, .error-explorer, .z-explorer, .ci-catcher, .u3-widget");
  Array.prototype.forEach.call(widgets, function (w) {
    var note = el("div", "print-widget-note",
      "<strong>This section has an interactive chart.</strong> Open it on the course reading site: " +
      '<a class="print-url" href="' + pageUrl + '">' + pageUrl + "</a>");
    w.parentNode.insertBefore(note, w);
  });

  // 1b. Spot the mistake: move each hidden explanation to an answers section at the end.
  var spots = document.querySelectorAll(".spot");
  if (spots.length) {
    var spotSection = el("section", "", "");
    spotSection.id = "print-spot-answers";
    spotSection.appendChild(el("h2", "", "Spot the mistake: answers"));
    Array.prototype.forEach.call(spots, function (sp, i) {
      var d = sp.querySelector("details");
      if (!d) return;
      var sum = d.querySelector("summary");
      if (sum) sum.parentNode.removeChild(sum);
      var item = el("div", "print-answer", "");
      item.appendChild(el("div", "pa-head", "Mistake " + (i + 1)));
      while (d.firstChild) item.appendChild(d.firstChild);
      spotSection.appendChild(item);
      d.parentNode.replaceChild(el("p", "print-widget-note", "The explanation is under \"Spot the mistake: answers\" at the end."), d);
    });
    main.appendChild(spotSection);
  }

  // PDF readers cannot expand the remaining worked examples.
  main.querySelectorAll("details").forEach(function (d) { d.open = true; });

  // 2. Check yourself
  var items = document.querySelectorAll(".check-yourself");
  if (items.length) {
    var section = el("section", "", "");
    section.id = "print-answers";
    section.appendChild(el("h2", "", "Answers to Check yourself"));
    Array.prototype.forEach.call(items, function (root, idx) {
      var n = idx + 1;
      var q = root.querySelector(".cy-question");
      var qtext = q ? q.textContent.trim() : "";
      var own = qtext.match(/^(\d+)\./);          // practice sets number their own questions
      var label = own ? own[1] : String(n);
      if (!own) {
        root.insertBefore(el("div", "cy-print-num", "Check yourself " + label), root.firstChild);
      }
      var type = root.getAttribute("data-type");
      var ans = root.getAttribute("data-answer");
      var text;
      if (type === "mc") {
        var labels = root.querySelectorAll(".cy-option span");
        var chosen = labels[parseInt(ans, 10) - 1];
        text = "Choice " + ans + (chosen ? ": " + chosen.innerHTML : "");
      } else if (type === "tf") {
        text = ans === "true" ? "True" : "False";
      } else {
        var tol = parseFloat(root.getAttribute("data-tolerance") || "0");
        text = ans + (tol > 0 ? " (within " + tol + " is accepted)" : "");
      }
      if (type !== "num") {
        root.querySelector(".cy-fieldset").appendChild(el("div", "cy-blank", "Your answer or working:"));
      }
      var ex = root.querySelector(".cy-explain");
      var item = el("div", "print-answer", "");
      item.appendChild(el("div", "pa-head", (own ? "Question " : "Check yourself ") + label + ". Answer: " + text));
      if (ex && ex.innerHTML.trim()) item.appendChild(el("div", "pa-body", ex.innerHTML));
      section.appendChild(item);
      // Plain text in place of the form controls (after the option labels were read above).
      Array.prototype.forEach.call(root.querySelectorAll("input[type=radio]"), function (r) {
        var mark = el("span", "cy-print-mark", "\u25CB");
        mark.setAttribute("aria-hidden", "true");
        r.parentNode.replaceChild(mark, r);
      });
      var field = root.querySelector("input.cy-input");
      if (field) field.parentNode.replaceChild(el("span", "cy-print-line", "&nbsp;"), field);
    });
    main.appendChild(section);
  }
  // 3. Links. The page is loaded from a file, so a link to another page of the site would be written into
  //    the PDF as a file:// address on the build machine. Point it at the public site (pageUrl is this page's
  //    address there); when the site URL is not known, leave the words and drop the link. Links inside the
  //    page (#...) and links to other sites are left alone.
  var publicUrl = /^https?:\/\//i.test(String(pageUrl || "")) ? String(pageUrl) : null;
  Array.prototype.forEach.call(document.querySelectorAll("a[href]"), function (a) {
    var raw = a.getAttribute("href");
    if (!raw || raw.charAt(0) === "#" || a.protocol !== "file:") return;
    if (publicUrl) {
      try { a.setAttribute("href", new URL(raw, publicUrl).href); return; } catch (e) { /* fall through */ }
    }
    a.removeAttribute("href");
  });
  window.__printReady = true;
})(window.__PAGE_URL__);
