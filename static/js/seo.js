/* Services & Gallery SEO sections: gallery filter chips + Load More, 3D tilt with light, magnetic buttons. */
(function () {
  "use strict";
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- Gallery: filter chips + Load More (10 at a time) ----------
     Tiles are laid out in groups of 5 (2 left, 1 big middle, 2 right). Each shown tile gets data-pos (wide screens)
     and data-mob (phones) from its place among the SHOWN tiles, so filters and a short last group still fill every row. */
  var POS = { 1: ["m"], 2: ["lm", "rt"], 3: ["lt", "m", "rt"], 4: ["l", "l", "m", "rt"], 5: ["l", "l", "m", "r", "r"] },
      MOB = { 1: ["f"], 2: ["h", "h"], 3: ["h", "f", "h"], 4: ["h", "h", "h", "h"], 5: ["h", "h", "f", "h", "h"] };
  $$(".gal-photos").forEach(function (grid) {
    var sec = grid.closest("section"), cards = $$(".gallery-item", grid), size = +grid.getAttribute("data-page-size") || 10,
        shown = size, filter = "all", more = sec.querySelector(".gal-more");
    function apply(pop) {
      var match = cards.filter(function (c) { return filter === "all" || c.getAttribute("data-cat") === filter; });
      cards.forEach(function (c) { c.hidden = true; c.classList.toggle("gal-pop", false); });
      var vis = match.slice(0, shown), n = vis.length;
      vis.forEach(function (c, i) {
        var g = i - i % 5, k = Math.min(5, n - g);
        c.setAttribute("data-pos", POS[k][i - g]); c.setAttribute("data-mob", MOB[k][i - g]);
        c.hidden = false; c.classList.add("in");
        if (pop) { c.style.animationDelay = (i % size) * 50 + "ms"; c.classList.add("gal-pop"); }
      });
      if (more) more.parentNode.hidden = match.length <= shown;
    }
    $$(".gal-chips button", sec).forEach(function (b) {
      b.addEventListener("click", function () {
        $$(".gal-chips button", sec).forEach(function (x) { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b); });
        filter = b.getAttribute("data-filter"); shown = size; apply(true);
      });
    });
    if (more) more.addEventListener("click", function () { shown += size; apply(true); });
    apply(false);
  });

  /* ---------- 3D tilt + moving light, magnetic buttons (mouse, wide screens only) ---------- */
  if (!window.matchMedia("(hover: hover) and (min-width: 1081px)").matches ||
      window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  $$(".seo-tilt, .album-card").forEach(function (el) {
    el.addEventListener("mousemove", function (e) {
      var r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      el.style.transform = "translateY(-10px) perspective(900px) rotateX(" + ((.5 - y) * 7) + "deg) rotateY(" + ((x - .5) * 7) + "deg)";
      el.style.setProperty("--mx", x * 100 + "%"); el.style.setProperty("--my", y * 100 + "%");
    });
    el.addEventListener("mouseleave", function () { el.style.transform = ""; });
  });
  $$(".seo-sec .magnetic").forEach(function (b) {
    b.addEventListener("mousemove", function (e) {
      var r = b.getBoundingClientRect();
      b.style.transform = "translate(" + (e.clientX - r.left - r.width / 2) * .18 + "px," + (e.clientY - r.top - r.height / 2) * .3 + "px)";
    });
    b.addEventListener("mouseleave", function () { b.style.transform = ""; });
  });
})();
