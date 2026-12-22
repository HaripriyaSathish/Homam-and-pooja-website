/* Locations page – city finder, region tabs, network map tips, live clocks, ritual-time finder,
   step progress line, 3D tilt + spotlight. Everything works from the HTML the sections render. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = window.matchMedia && matchMedia("(hover: hover) and (pointer: fine)").matches;

  /* ---------- region tabs (sliding ink) ---------- */
  var tabs = $$(".loc-tab"), ink = $(".loc-tab-ink"), regions = $$(".loc-region");
  function moveInk(tab) {
    if (!ink || !tab) return;
    ink.style.width = tab.offsetWidth + "px";
    ink.style.height = tab.offsetHeight + "px";
    ink.style.transform = "translate(" + tab.offsetLeft + "px," + tab.offsetTop + "px)";
  }
  function setTab(id, scroll) {
    tabs.forEach(function (t) {
      var on = t.getAttribute("data-tab") === String(id);
      t.classList.toggle("active", on); t.setAttribute("aria-pressed", on);
      if (on) { moveInk(t); t.scrollIntoView({ block: "nearest", inline: "center", behavior: reduce ? "auto" : "smooth" }); }
    });
    regions.forEach(function (r) { r.classList.toggle("gone", id !== "all" && r.getAttribute("data-region") !== String(id)); });
    if (scroll) { var s = $("#where-we-serve"); if (s) s.scrollIntoView({ behavior: reduce ? "auto" : "smooth" }); }
  }
  tabs.forEach(function (t) {
    t.addEventListener("click", function () { clearSearch(); setTab(t.getAttribute("data-tab"), false); });
  });
  document.addEventListener("click", function (e) {   // globe card “See cities” → that region's tab
    var a = e.target.closest && e.target.closest("[data-goto-region]");
    if (!a) return;
    e.preventDefault(); clearSearch(); setTab(a.getAttribute("data-goto-region"), true);
  });
  window.addEventListener("load", function () { moveInk($(".loc-tab.active")); });
  window.addEventListener("resize", function () { moveInk($(".loc-tab.active")); });

  /* ---------- city finder ---------- */
  var input = $("#locSearch"), status = $("#locSearchStatus"), clear = $(".loc-search-clear"), none = $(".loc-nomatch");
  var cards = $$(".loc-card");
  function norm(s) { return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").trim(); }
  function runSearch() {
    if (!input) return;
    var q = norm(input.value), hits = 0, first = null;
    if (q) setTab("all", false);
    cards.forEach(function (c) {
      var m = q && norm(c.getAttribute("data-search")).indexOf(q) !== -1;
      c.classList.toggle("match", !!m);
      c.classList.toggle("fade", !!q && !m);
      if (m) { hits++; if (!first) first = c; }
    });
    regions.forEach(function (r) { r.classList.toggle("dim", !!q && !r.querySelector(".loc-card.match")); });
    if (none) none.hidden = !(q && !hits);
    if (clear) clear.hidden = !q;
    $$(".loc-quick button").forEach(function (b) { b.classList.toggle("on", norm(b.getAttribute("data-q")) === q); });
    if (status) {
      var say = function (k, d) { return (status.getAttribute("data-" + k) || d).replace("{count}", hits).replace("{q}", input.value.trim()); };
      status.textContent = !q ? "" : hits ? (hits === 1 ? say("one", "{count} location matches “{q}”") : say("many", "{count} locations match “{q}”"))
        : say("none", "No listed location matches – our team can still help.");
    }
    return first;
  }
  function clearSearch() { if (input && input.value) { input.value = ""; runSearch(); } }
  function goFirst() {
    var first = runSearch();
    var target = first || none;
    if (target) target.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "center" });
  }
  if (input) {
    var t;
    input.addEventListener("input", function () { clearTimeout(t); t = setTimeout(runSearch, 120); });
    input.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); goFirst(); } });
  }
  if (clear) clear.addEventListener("click", function () { clearSearch(); input.focus(); });
  $$(".loc-quick button").forEach(function (b) {
    b.addEventListener("click", function () { input.value = b.getAttribute("data-q"); goFirst(); });
  });
  var findBtn = $(".loc-find-btn");
  if (findBtn && input) findBtn.addEventListener("click", function (e) {
    if (input.value.trim()) { e.preventDefault(); goFirst(); }
  });

  /* ---------- network map: tooltip + pin opens its region ---------- */
  var frame = $(".loc-map-frame"), tip = $(".loc-map-tip");
  function showTip(pin) {
    if (!frame || !tip) return;
    var dot = pin.querySelector(".pin-dot").getBoundingClientRect(), box = frame.getBoundingClientRect();
    tip.querySelector("b").textContent = pin.getAttribute("data-title");
    tip.querySelector("span").textContent = pin.getAttribute("data-tip");
    var x = dot.left + dot.width / 2 - box.left;
    x = Math.max(100, Math.min(box.width - 100, x));
    tip.style.left = x + "px"; tip.style.top = (dot.top - box.top) + "px";
    tip.hidden = false;
    $$(".loc-pin").forEach(function (p) { p.classList.toggle("on", p === pin); });
  }
  function hideTip() { if (tip) tip.hidden = true; $$(".loc-pin").forEach(function (p) { p.classList.remove("on"); }); }
  $$(".loc-pin").forEach(function (pin) {
    pin.addEventListener("mouseenter", function () { showTip(pin); });
    pin.addEventListener("focus", function () { showTip(pin); });
    pin.addEventListener("mouseleave", hideTip);
    pin.addEventListener("blur", hideTip);
    pin.addEventListener("click", function (e) {
      e.preventDefault(); clearSearch(); setTab(pin.getAttribute("data-region"), true);
    });
  });

  /* ---------- live clocks ---------- */
  var fmtCache = {};
  function fmt(tz) {
    if (!fmtCache[tz]) {
      try { fmtCache[tz] = new Intl.DateTimeFormat("en-US", { timeZone: tz, hour: "numeric", minute: "2-digit", hour12: true }); }
      catch (e) { fmtCache[tz] = null; }
    }
    return fmtCache[tz];
  }
  var clocks = $$("[data-clock-tz]"), ist = $$("[data-ist-clock]");
  function tick() {
    var now = new Date();
    clocks.forEach(function (el) { var f = fmt(el.getAttribute("data-clock-tz")); if (f) el.textContent = f.format(now); });
    ist.forEach(function (el) { var f = fmt("Asia/Kolkata"); if (f) el.textContent = f.format(now); });
    // analogue dial in the time-zone card shows India time
    var dial = $(".loc-tz-clock .dial");
    if (dial) {
      var p = wall(now, "Asia/Kolkata");
      dial.querySelector(".h").style.transform = "rotate(" + ((p.h % 12) * 30 + p.m * .5) + "deg)";
      dial.querySelector(".m").style.transform = "rotate(" + (p.m * 6) + "deg)";
      dial.querySelector(".s").style.transform = "rotate(" + (p.s * 6) + "deg)";
    }
  }
  /* wall-clock parts of an instant in a time zone */
  var partsCache = {};
  function wall(date, tz) {
    if (!partsCache[tz]) partsCache[tz] = new Intl.DateTimeFormat("en-US", { timeZone: tz, hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit" });
    var o = {};
    partsCache[tz].formatToParts(date).forEach(function (x) { o[x.type] = x.value; });
    return { y: +o.year, mo: +o.month, d: +o.day, h: +o.hour % 24, m: +o.minute, s: +o.second };
  }
  if (clocks.length || ist.length || $(".loc-tz-clock")) { tick(); setInterval(tick, 1000); }

  /* ---------- ritual-time finder ---------- */
  var city = $("#tzCity"), date = $("#tzDate"), time = $("#tzTime"), out = $("#tzOut"), diff = $("#tzDiff");
  function hrs(min) {
    var a = Math.abs(min), h = Math.floor(a / 60), r = a % 60;
    var txt = (h ? h : "") + (r === 30 ? "½" : r === 45 ? "¾" : r === 15 ? "¼" : r ? ":" + r : "");
    if (!h && r === 30) txt = "½";
    var dw = diff || {getAttribute: function () { return null; }};
    return txt + " " + (a === 60 ? (dw.getAttribute("data-hour") || "hour") : (dw.getAttribute("data-hours") || "hours"));
  }
  function convert() {
    if (!city || !date || !time || !out) return;
    if (!date.value) { var n = wall(new Date(), "Asia/Kolkata"); date.value = n.y + "-" + String(n.mo).padStart(2, "0") + "-" + String(n.d).padStart(2, "0"); }
    var d = date.value.split("-"), tm = (time.value || "07:00").split(":");
    var instant = new Date(Date.UTC(+d[0], +d[1] - 1, +d[2], +tm[0], +tm[1]) - 330 * 60000);
    var tz = city.value, name = city.options[city.selectedIndex].getAttribute("data-name");
    var local = new Intl.DateTimeFormat("en-GB", { timeZone: tz, weekday: "short", day: "numeric", month: "short", hour: "numeric", minute: "2-digit", hour12: true }).format(instant);
    var w = wall(instant, tz);
    var mins = Math.round((Date.UTC(w.y, w.mo - 1, w.d, w.h, w.m) - Date.UTC(+d[0], +d[1] - 1, +d[2], +tm[0], +tm[1])) / 60000);
    out.textContent = local;
    out.classList.remove("flip"); void out.offsetWidth; out.classList.add("flip");
    var dt = function (k, d) { return diff.getAttribute("data-" + k) || d; };
    diff.textContent = name + ": " + (mins === 0 ? dt("same", "same time as India") : (mins < 0 ? dt("behind", "{hours} behind India on this date") : dt("ahead", "{hours} ahead of India on this date")).replace("{hours}", hrs(mins)));
    // light up the table row that names this place
    $$(".loc-tz-table tbody tr").forEach(function (tr) {
      tr.classList.toggle("on", (tr.firstElementChild.textContent || "").indexOf(name) !== -1);
    });
  }
  if (city) {
    var pre = $$("option", city).filter(function (o) { return o.getAttribute("data-name") === "New Jersey"; })[0];
    if (pre) pre.selected = true;
    [city, date, time].forEach(function (el) { el && el.addEventListener("change", convert); el && el.addEventListener("input", convert); });
    convert();
  }

  /* ---------- steps: play by themselves once the section is on screen – the gold line runs from step to step,
     each step lights up in turn (the current one pulses), then it pauses and plays again. Hover pauses it. ---------- */
  var list = $(".loc-step-list");
  if (list) {
    var line = $(".loc-step-line i", list), steps = $$(".loc-step", list), n = steps.length;
    var cur = -1, timer = null, onScreen = false, held = false, STEP = 1500, REST = 2600;
    var paint = function (i) {
      steps.forEach(function (s, k) { s.classList.toggle("lit", k <= i); s.classList.toggle("now", k === i); });
      if (line) line.style.setProperty("--p", n > 1 ? Math.max(0, i) / (n - 1) : 1);
    };
    var next = function () {
      clearTimeout(timer);
      if (!onScreen || held) return;
      if (cur >= n - 1) {                  // finished: rest, then clear and start again
        timer = setTimeout(function () { cur = -1; paint(-1); timer = setTimeout(next, 700); }, REST);
        return;
      }
      cur++; paint(cur);
      timer = setTimeout(next, STEP);
    };
    if (reduce || !("IntersectionObserver" in window)) paint(n - 1);
    else {
      paint(-1);
      new IntersectionObserver(function (en) {
        onScreen = en[0].isIntersecting;
        if (onScreen) { if (!timer) timer = setTimeout(next, 400); } else { clearTimeout(timer); timer = null; }
      }, { threshold: .35 }).observe(list);
      list.addEventListener("mouseenter", function () { held = true; clearTimeout(timer); timer = null; });
      list.addEventListener("mouseleave", function () { held = false; if (onScreen) timer = setTimeout(next, 600); });
      steps.forEach(function (s, k) {   // pointing at a step shows the line up to it
        s.addEventListener("mouseenter", function () { cur = k; paint(k); });
      });
    }
  }

  /* ---------- 3D tilt + spotlight + magnetic buttons (mouse only) ---------- */
  if (fine && !reduce) {
    $$(".tilt").forEach(function (el) {
      el.addEventListener("mousemove", function (e) {
        var r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        el.style.setProperty("--ry", ((x - .5) * 10).toFixed(2) + "deg");
        el.style.setProperty("--rx", ((.5 - y) * 10).toFixed(2) + "deg");
        el.style.setProperty("--mx", (x * 100).toFixed(1) + "%");
        el.style.setProperty("--my", (y * 100).toFixed(1) + "%");
      });
      el.addEventListener("mouseleave", function () { el.style.setProperty("--rx", "0deg"); el.style.setProperty("--ry", "0deg"); });
    });
    $$(".magnetic").forEach(function (b) {
      b.addEventListener("mousemove", function (e) {
        var r = b.getBoundingClientRect();
        b.style.transform = "translate(" + ((e.clientX - r.left - r.width / 2) * .18).toFixed(1) + "px," + ((e.clientY - r.top - r.height / 2) * .3).toFixed(1) + "px)";
      });
      b.addEventListener("mouseleave", function () { b.style.transform = ""; });
    });
  }
})();

/* ---------- Globes: dotted gold continents on a turning red sphere, region pins + arcs from the hub.
   #locGlobe = banner (spins on its own); #locGlobeBig = “One Team” globe that turns to each region in turn and
   drops a pointing marker on it, with a card listing its cities. Pins: admin → Locations – Countries (map pin). ---------- */
(function () {
  "use strict";
  var data = document.getElementById("locGlobePins");
  var pins = []; try { pins = JSON.parse(data ? data.textContent : "[]") || []; } catch (e) {}
  var D2R = Math.PI / 180, TAU = Math.PI * 2;
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* rough continent outlines (longitude, latitude) – only used to place the gold dots */
  var LAND = [
    [[-168,66],[-162,70],[-140,70],[-125,71],[-95,72],[-80,68],[-62,60],[-55,52],[-66,45],[-70,42],[-76,35],[-81,31],[-80,25],[-83,29],[-90,30],[-97,27],[-97,21],[-90,21],[-87,15],[-83,9],[-79,8],[-92,15],[-105,20],[-110,23],[-117,32],[-124,40],[-124,48],[-133,56],[-150,60],[-165,60]],
    [[-50,60],[-42,60],[-20,70],[-20,80],[-60,82],[-72,77],[-55,68]],
    [[-80,9],[-72,12],[-62,10],[-50,0],[-35,-5],[-39,-15],[-48,-26],[-58,-35],[-65,-42],[-68,-52],[-73,-50],[-73,-40],[-71,-30],[-70,-18],[-76,-14],[-81,-5],[-80,0],[-78,7]],
    [[-10,36],[-9,43],[-2,44],[-4,48],[2,51],[8,54],[10,58],[5,62],[12,66],[20,70],[30,70],[40,67],[40,55],[30,45],[28,41],[23,37],[20,40],[16,38],[12,44],[8,44],[3,43],[-1,37]],
    [[-5,50],[1,51],[1,53],[-2,56],[-3,58.5],[-6,58],[-5,55],[-3,54],[-5,52]],
    [[-17,21],[-10,30],[-5,36],[10,37],[20,32],[32,31],[35,28],[43,12],[51,12],[44,0],[40,-10],[40,-16],[35,-24],[32,-29],[27,-34],[20,-35],[18,-30],[12,-17],[13,-6],[9,4],[0,5],[-8,4],[-13,8],[-17,14]],
    [[35,28],[34,32],[48,30],[56,26],[59,22],[52,16],[44,13],[39,20]],
    [[40,67],[60,70],[80,73],[105,78],[140,72],[170,70],[180,66],[160,60],[142,54],[140,46],[128,40],[122,31],[120,23],[108,21],[106,10],[100,13],[98,8],[103,1],[100,6],[98,16],[92,22],[88,22],[80,15],[78,8],[73,18],[70,22],[66,25],[57,26],[50,30],[48,30],[44,38],[36,36],[30,45],[40,55]],
    [[130,31],[136,34],[141,38],[142,45],[140,42],[135,35]],
    [[95,5],[106,-6],[102,-4]], [[109,1],[118,7],[119,-1],[114,-4],[110,-2]], [[131,-1],[150,-6],[141,-9]],
    [[114,-22],[122,-18],[130,-12],[137,-12],[142,-11],[146,-19],[153,-26],[150,-37],[141,-38],[135,-35],[129,-32],[116,-35],[114,-28]],
    [[44,-25],[50,-15],[49,-12],[44,-17]], [[80,6],[82,7.5],[80,9.8]]
  ];
  function inside(lon, lat, poly) {
    var c = false;
    for (var i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      var xi = poly[i][0], yi = poly[i][1], xj = poly[j][0], yj = poly[j][1];
      if ((yi > lat) !== (yj > lat) && lon < (xj - xi) * (lat - yi) / (yj - yi) + xi) c = !c;
    }
    return c;
  }
  var dots = [];
  for (var lat = -56; lat <= 80; lat += 2.4) {
    var step = 2.4 / Math.max(Math.cos(lat * D2R), .25);
    for (var lon = -180; lon < 180; lon += step) {
      for (var k = 0; k < LAND.length; k++) if (inside(lon, lat, LAND[k])) { dots.push([lon * D2R, lat * D2R]); break; }
    }
  }
  var hubIdx = -1;
  pins.forEach(function (p, i) { if (p.hub) hubIdx = i; });

  /* real country shapes + borders (Natural Earth 1:110m, world-atlas package). If it cannot load,
     the dotted continents above are drawn instead. Countries named in a region / its cities glow gold. */
  var WORLD_URL = "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json";
  var ALIAS = { "usa": "united states of america", "united states": "united states of america", "us": "united states of america",
    "uk": "united kingdom", "england": "united kingdom", "uae": "united arab emirates", "dubai": "united arab emirates",
    "abu dhabi": "united arab emirates", "doha": "qatar", "kuala lumpur": "malaysia", "sri lanka": "sri lanka",
    "new zealand": "new zealand", "south africa": "south africa" };
  var CITY_COUNTRY = {};   // big cities whose country is not in the region name
  ["arizona","california","chicago","florida","los angeles","miami","michigan","new jersey","new york","texas"].forEach(function (c) { CITY_COUNTRY[c] = "united states of america"; });
  ["chennai","coimbatore","bengaluru","hyderabad","mumbai","delhi"].forEach(function (c) { CITY_COUNTRY[c] = "india"; });
  ["london","manchester","birmingham"].forEach(function (c) { CITY_COUNTRY[c] = "united kingdom"; });
  ["toronto","vancouver"].forEach(function (c) { CITY_COUNTRY[c] = "canada"; });
  ["sydney","melbourne","perth"].forEach(function (c) { CITY_COUNTRY[c] = "australia"; });
  var featureRegion = {};   // country name (lower case) → pin index
  pins.forEach(function (pin, i) {
    var words = String(pin.name).split(/\s*(?:&|,|\band\b)\s*/i).concat(String(pin.cities || "").split(/\s*·\s*/));
    words.forEach(function (w) {
      w = w.trim().toLowerCase(); if (!w) return;
      var n = ALIAS[w] || CITY_COUNTRY[w] || w;
      if (!(n in featureRegion)) featureRegion[n] = i;
    });
  });
  var world = null, worldAt = 0;
  function decodeWorld(topo) {
    var tf = topo.transform, arcs = topo.arcs.map(function (a) {
      var x = 0, y = 0;
      return a.map(function (p) {
        if (tf) { x += p[0]; y += p[1]; return [x * tf.scale[0] + tf.translate[0], y * tf.scale[1] + tf.translate[1]]; }
        return p;
      });
    });
    function ring(ids) {
      var out = [];
      ids.forEach(function (i, k) {
        var a = i < 0 ? arcs[~i].slice().reverse() : arcs[i];
        for (var j = (k ? 1 : 0); j < a.length; j++) out.push(a[j]);
      });
      return out.map(function (p) { var f = p[1] * D2R; return [p[0] * D2R, Math.cos(f), Math.sin(f)]; });
    }
    var list = [];
    (topo.objects.countries.geometries || []).forEach(function (g) {
      var name = (g.properties && g.properties.name) || "";
      if (name === "Antarctica" || !g.arcs) return;
      var polys = g.type === "Polygon" ? [g.arcs] : g.type === "MultiPolygon" ? g.arcs : [];
      var rings = []; polys.forEach(function (poly) { poly.forEach(function (r) { rings.push(ring(r)); }); });
      var lon = rings[0] && rings[0][0] ? rings[0][0][0] : 0;
      var key = name.toLowerCase(), reg = key in featureRegion ? featureRegion[key] : -1;
      list.push({ name: name, rings: rings, region: reg, delay: ((lon / D2R + 180) / 360) * 1400 + Math.random() * 300 });
    });
    return list;
  }
  if (window.fetch && (document.getElementById("locGlobe") || document.getElementById("locGlobeBig"))) {
    fetch(WORLD_URL).then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (t) { world = decodeWorld(t); worldAt = performance.now(); }).catch(function () {});
  }
  /* twinkling stars around the globe */
  var stars = []; for (var si = 0; si < 46; si++) stars.push({ a: Math.random() * Math.PI * 2, d: 1.08 + Math.random() * .2, s: .6 + Math.random() * 1.4, p: Math.random() * 6 });

  function slerp(a, b, t) {
    var va = [Math.cos(a[1]) * Math.cos(a[0]), Math.cos(a[1]) * Math.sin(a[0]), Math.sin(a[1])];
    var vb = [Math.cos(b[1]) * Math.cos(b[0]), Math.cos(b[1]) * Math.sin(b[0]), Math.sin(b[1])];
    var d = Math.acos(Math.max(-1, Math.min(1, va[0] * vb[0] + va[1] * vb[1] + va[2] * vb[2]))) || 1e-6;
    var s1 = Math.sin((1 - t) * d) / Math.sin(d), s2 = Math.sin(t * d) / Math.sin(d);
    var v = [va[0] * s1 + vb[0] * s2, va[1] * s1 + vb[1] * s2, va[2] * s1 + vb[2] * s2];
    return [Math.atan2(v[1], v[0]), Math.atan2(v[2], Math.sqrt(v[0] * v[0] + v[1] * v[1]))];
  }
  function wrap(a) { return ((a + Math.PI) % TAU + TAU) % TAU - Math.PI; }
  function easeOutBack(t) { var c = 1.7; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); }

  function Globe(canvas, opt) {
    var ctx = canvas.getContext("2d"), self = this;
    var size, R, cx, cy;
    this.rot = (hubIdx >= 0 ? pins[hubIdx].lon * D2R : 1.4) - (opt.pointer ? 0 : .9);
    this.tilt = 18 * D2R; this.targetRot = null; this.targetTilt = 18 * D2R;
    this.focus = -1; this.focusAt = 0; this.spin = opt.spin || 0;
    this.resize = function () {
      var dpr = Math.min(window.devicePixelRatio || 1, 2), w = canvas.clientWidth || 420;
      canvas.width = canvas.height = Math.round(w * dpr);
      size = w; R = w * (opt.pointer ? .4 : .42); cx = cy = w / 2;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    function proj(lam, phi, lift) {
      var l = lam - self.rot, cp = Math.cos(phi), r = R * (lift || 1), sT = Math.sin(self.tilt), cT = Math.cos(self.tilt);
      return { x: cx + r * cp * Math.sin(l), y: cy - r * (cT * Math.sin(phi) - sT * cp * Math.cos(l)), z: sT * Math.sin(phi) + cT * cp * Math.cos(l) };
    }
    this.project = function (i) { return proj(pins[i].lon * D2R, pins[i].lat * D2R); };
    function line(fn) {
      ctx.beginPath(); var on = false;
      for (var t = -Math.PI; t <= Math.PI + .001; t += Math.PI / 60) {
        var p = fn(t);
        if (p.z < 0) { on = false; continue; }
        on ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y); on = true;
      }
      ctx.stroke();
    }
    function glow(x, y, r, color, a, blur) {
      ctx.save(); ctx.globalAlpha = a == null ? 1 : a; ctx.shadowColor = "#FBC158"; ctx.shadowBlur = blur || 12;
      ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fillStyle = color; ctx.fill(); ctx.restore();
    }
    function drawWorld(time) {
      var sT = Math.sin(self.tilt), cT = Math.cos(self.tilt), since = time - worldAt;
      var breathe = reduce ? .5 : .5 + .5 * Math.sin(time / 1100);
      ctx.lineJoin = "round";
      for (var c = 0; c < world.length; c++) {
        var C = world[c], reveal = reduce ? 1 : Math.max(0, Math.min(1, (since - C.delay) / 700));
        if (!reveal) continue;
        var served = C.region >= 0, focused = served && C.region === self.focus;
        ctx.beginPath(); var any = false, segs = [];
        for (var r = 0; r < C.rings.length; r++) {
          var ring = C.rings[r], pts = new Array(ring.length), vis = false;
          for (var k = 0; k < ring.length; k++) {
            var P = ring[k], l = P[0] - self.rot, cl = Math.cos(l);
            var x = P[1] * Math.sin(l), y = cT * P[2] - sT * P[1] * cl, z = sT * P[2] + cT * P[1] * cl;
            if (z > 0) vis = true;
            pts[k] = [x, y, z];
          }
          if (!vis) continue;
          any = true; segs.push(pts);
          for (k = 0; k < pts.length; k++) {
            var q = pts[k], X = q[0], Y = q[1];
            if (q[2] < 0) { var m = Math.sqrt(X * X + Y * Y) || 1; X /= m; Y /= m; }   // hidden side → onto the rim
            var px = cx + R * X, py = cy - R * Y;
            k ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
          }
          ctx.closePath();
        }
        if (!any) continue;
        var a = reveal;
        ctx.fillStyle = focused ? "rgba(255,214,120," + ((.62 + .25 * breathe) * a).toFixed(3) + ")"
          : served ? "rgba(251,193,88," + ((.4 + .2 * breathe) * a).toFixed(3) + ")"
          : "rgba(251,193,88," + (.13 * a).toFixed(3) + ")";
        if (focused || served) { ctx.save(); ctx.shadowColor = "rgba(251,193,88,.9)"; ctx.shadowBlur = focused ? 18 : 8; ctx.fill(); ctx.restore(); }
        else ctx.fill();
        // borders: visible parts only
        ctx.beginPath();
        for (var sg = 0; sg < segs.length; sg++) {
          var pp = segs[sg], pen = false;
          for (k = 0; k <= pp.length; k++) {
            var q3 = pp[k % pp.length];
            if (q3[2] <= 0) { pen = false; continue; }
            var bx = cx + R * q3[0], by = cy - R * q3[1];
            pen ? ctx.lineTo(bx, by) : ctx.moveTo(bx, by); pen = true;
          }
        }
        ctx.strokeStyle = served ? "rgba(255,236,190," + (.85 * a).toFixed(3) + ")" : "rgba(255,214,140," + (.38 * a).toFixed(3) + ")";
        ctx.lineWidth = focused ? 1.3 : served ? .9 : .55;
        ctx.stroke();
      }
    }
    this.draw = function (time, dt) {
      // motion: ease to the focused region, otherwise spin slowly
      if (self.targetRot != null) {
        var d = wrap(self.targetRot - self.rot);
        self.rot += d * Math.min(1, dt * .0035);
        self.tilt += (self.targetTilt - self.tilt) * Math.min(1, dt * .0035);
      } else if (!self.dragging) self.rot += self.spin * dt;
      ctx.clearRect(0, 0, size, size);
      for (var st = 0; st < stars.length; st++) {
        var S = stars[st], tw = reduce ? .6 : .35 + .65 * Math.abs(Math.sin(time / 900 + S.p));
        var sa = S.a + (reduce ? 0 : time * .00002);
        glow(cx + Math.cos(sa) * R * S.d, cy + Math.sin(sa) * R * S.d, S.s * tw, "#FFE3A3", tw * .9, 6);
      }
      var g = ctx.createRadialGradient(cx - R * .35, cy - R * .4, R * .1, cx, cy, R);
      g.addColorStop(0, "#c2271c"); g.addColorStop(.55, "#860803"); g.addColorStop(1, "#3d0402");
      ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.fillStyle = g; ctx.fill();
      ctx.lineWidth = .7; ctx.strokeStyle = "rgba(251,193,88,.16)";
      for (var la = -60; la <= 60; la += 30) line(function (t) { return proj(t, la * D2R); });
      for (var lo = -180; lo < 180; lo += 30) line(function (t) { return proj(lo * D2R, t / 2); });
      if (world) drawWorld(time);
      else {
        var ds = opt.pointer ? 2.1 : 1.9;
        for (var i = 0; i < dots.length; i++) {
          var p = proj(dots[i][0], dots[i][1]);
          if (p.z <= 0) continue;
          ctx.fillStyle = "rgba(255," + (190 + Math.round(p.z * 40)) + ",110," + (.22 + p.z * .72).toFixed(2) + ")";
          ctx.fillRect(p.x - ds / 2, p.y - ds / 2, ds, ds);
        }
      }
      // light sweep gliding across the sphere
      if (!reduce) {
        var sw = ((time / 5200) % 1.6) - .3, sx = cx - R + sw * 2 * R;
        ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.clip();
        var sg = ctx.createLinearGradient(sx - R * .35, cy - R, sx + R * .35, cy + R);
        sg.addColorStop(0, "rgba(255,227,163,0)"); sg.addColorStop(.5, "rgba(255,227,163,.13)"); sg.addColorStop(1, "rgba(255,227,163,0)");
        ctx.fillStyle = sg; ctx.fillRect(cx - R, cy - R, R * 2, R * 2); ctx.restore();
      }
      if (hubIdx >= 0) {
        var h = [pins[hubIdx].lon * D2R, pins[hubIdx].lat * D2R];
        pins.forEach(function (pin, n) {
          if (n === hubIdx) return;
          var b = [pin.lon * D2R, pin.lat * D2R], on = n === self.focus, prog = ((time / 2600 + n * .37) % 1.6);
          ctx.beginPath(); var started = false;
          for (var s = 0; s <= 44; s++) {
            var t = s / 44, q = slerp(h, b, t), pp = proj(q[0], q[1], 1 + .16 * Math.sin(Math.PI * t));
            if (pp.z < -.05) { started = false; continue; }
            started ? ctx.lineTo(pp.x, pp.y) : ctx.moveTo(pp.x, pp.y); started = true;
          }
          ctx.strokeStyle = on ? "rgba(255,227,163,.95)" : "rgba(251,193,88," + (self.focus >= 0 ? .3 : .55) + ")";
          ctx.lineWidth = on ? 2 : 1.2; ctx.stroke();
          if (prog <= 1) {
            for (var tr = 7; tr >= 0; tr--) {   // comet: bright head with a fading tail
              var tp = prog - tr * .018; if (tp < 0) continue;
              var q2 = slerp(h, b, tp), lp = proj(q2[0], q2[1], 1 + .16 * Math.sin(Math.PI * tp));
              if (lp.z > -.05) glow(lp.x, lp.y, (on ? 3.6 : 2.8) * (1 - tr / 9), tr ? "#FFE3A3" : "#fff", 1 - tr / 8, tr ? 4 : 14);
            }
          }
        });
      }
      pins.forEach(function (pin, n) {
        var p = proj(pin.lon * D2R, pin.lat * D2R);
        if (p.z <= .02) return;
        var a = Math.min(1, p.z * 2.2), pulse = (time / 1400 + n * .3) % 1;
        ctx.beginPath(); ctx.arc(p.x, p.y, 4 + pulse * 14, 0, TAU);
        ctx.strokeStyle = "rgba(251,193,88," + ((1 - pulse) * .8 * a).toFixed(2) + ")"; ctx.lineWidth = 1.5; ctx.stroke();
        glow(p.x, p.y, pin.hub ? 5.5 : 4, pin.hub ? "#fff" : "#FBC158", a);
        if (opt.labels && n !== self.focus && p.z > .35) {
          ctx.font = "600 " + Math.max(10, size * (opt.pointer ? .024 : .028)) + "px Poppins, sans-serif"; ctx.textAlign = "center";
          ctx.lineWidth = 3; ctx.strokeStyle = "rgba(61,4,2," + (.85 * a) + ")"; ctx.fillStyle = "rgba(255,255,255," + a + ")";
          ctx.strokeText(pin.name, p.x, p.y - 11); ctx.fillText(pin.name, p.x, p.y - 11);
        }
      });
      // pointing marker on the focused region: beam + bouncing teardrop + surface ripples
      self.marker = null;
      if (opt.pointer && self.focus >= 0) {
        var fp = self.project(self.focus);
        if (fp.z > .05) {
          var k2 = Math.min(1, (time - self.focusAt) / 900), e = reduce ? 1 : easeOutBack(k2), hgt = Math.max(14, size * .09) * e;
          var bob = reduce ? 0 : Math.sin(time / 420) * 3 * k2, top = fp.y - hgt - bob;
          for (var rr = 0; rr < 3; rr++) {
            var ph = ((time / 1600) + rr / 3) % 1;
            ctx.save(); ctx.translate(fp.x, fp.y); ctx.scale(1, .42);
            ctx.beginPath(); ctx.arc(0, 0, 6 + ph * 34, 0, TAU);
            ctx.strokeStyle = "rgba(255,227,163," + (.7 * (1 - ph)).toFixed(2) + ")"; ctx.lineWidth = 2; ctx.stroke(); ctx.restore();
          }
          var bg = ctx.createLinearGradient(0, top, 0, fp.y);
          bg.addColorStop(0, "rgba(255,227,163,.95)"); bg.addColorStop(1, "rgba(255,227,163,0)");
          ctx.fillStyle = bg; ctx.fillRect(fp.x - 1.5, top, 3, fp.y - top);
          var mr = Math.max(10, size * .028);
          ctx.save(); ctx.shadowColor = "rgba(0,0,0,.45)"; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4;
          ctx.beginPath(); ctx.moveTo(fp.x, top + mr * 1.9);
          ctx.bezierCurveTo(fp.x - mr * 1.2, top + mr * .6, fp.x - mr, top - mr, fp.x, top - mr);
          ctx.bezierCurveTo(fp.x + mr, top - mr, fp.x + mr * 1.2, top + mr * .6, fp.x, top + mr * 1.9);
          var mg = ctx.createLinearGradient(fp.x - mr, top - mr, fp.x + mr, top + mr);
          mg.addColorStop(0, "#FFE3A3"); mg.addColorStop(.5, "#FBC158"); mg.addColorStop(1, "#D9952E");
          ctx.fillStyle = mg; ctx.fill(); ctx.restore();
          ctx.beginPath(); ctx.arc(fp.x, top, mr * .42, 0, TAU); ctx.fillStyle = "#8f0202"; ctx.fill();
          self.marker = { x: fp.x, y: top - mr, z: fp.z };
          if (opt.focusLabel && k2 > .6) {   // country page banner: the country's name in a gold pill above the marker
            var label = pins[self.focus].name, fs = Math.max(12, size * .036);
            ctx.font = "700 " + fs + "px Poppins, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
            var tw = ctx.measureText(label).width + fs * 1.4, th = fs * 1.9, lx = fp.x, ly = top - mr - th * .9;
            var la = Math.min(1, (k2 - .6) / .4);
            ctx.globalAlpha = la;
            ctx.beginPath();
            if (ctx.roundRect) ctx.roundRect(lx - tw / 2, ly - th / 2, tw, th, th / 2); else ctx.rect(lx - tw / 2, ly - th / 2, tw, th);
            var lg = ctx.createLinearGradient(lx - tw / 2, 0, lx + tw / 2, 0);
            lg.addColorStop(0, "#FFE3A3"); lg.addColorStop(1, "#E9A93C");
            ctx.fillStyle = lg; ctx.shadowColor = "rgba(0,0,0,.35)"; ctx.shadowBlur = 12; ctx.fill(); ctx.shadowBlur = 0;
            ctx.fillStyle = "#6e0904"; ctx.fillText(label, lx, ly + 1);
            ctx.globalAlpha = 1; ctx.textBaseline = "alphabetic";
          }
        }
      }
      var rim = ctx.createRadialGradient(cx, cy, R * .82, cx, cy, R * 1.04);
      rim.addColorStop(0, "rgba(251,193,88,0)"); rim.addColorStop(.85, "rgba(251,193,88,.35)"); rim.addColorStop(1, "rgba(251,193,88,0)");
      ctx.beginPath(); ctx.arc(cx, cy, R * 1.04, 0, TAU); ctx.fillStyle = rim; ctx.fill();
      var gl = ctx.createRadialGradient(cx - R * .45, cy - R * .5, 0, cx - R * .45, cy - R * .5, R * .7);
      gl.addColorStop(0, "rgba(255,255,255,.18)"); gl.addColorStop(1, "rgba(255,255,255,0)");
      ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.fillStyle = gl; ctx.fill();
    };
    this.pinAt = function (x, y) {   // nearest visible pin to a point on the canvas
      var best = -1, bd = 22 * 22;
      pins.forEach(function (pin, i) {
        var p = self.project(i); if (p.z <= .05) return;
        var d = (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y); if (d < bd) { bd = d; best = i; }
      });
      return best;
    };
    this.setFocus = function (i, now) {
      self.focus = i; self.focusAt = now;
      self.targetRot = pins[i].lon * D2R;
      self.targetTilt = Math.max(-25, Math.min(40, pins[i].lat * .7)) * D2R;
    };
    this.resize();
  }

  var globes = [];
  var small = document.getElementById("locGlobe");
  if (small && small.getContext) {
    /* country page: data-focus = that country's id → the globe turns to it and drops the marker; otherwise it spins */
    var focusIdx = -1, fid = small.getAttribute("data-focus");
    if (fid) pins.forEach(function (p, i) { if (String(p.id) === fid) focusIdx = i; });
    var bannerGlobe = new Globe(small, { spin: focusIdx >= 0 ? 0 : .00012, labels: true, pointer: focusIdx >= 0, focusLabel: focusIdx >= 0 });
    if (focusIdx >= 0) {
      bannerGlobe.rot = pins[focusIdx].lon * D2R - (reduce ? 0 : 2.4);   // start turned away, then roll round to the country
      bannerGlobe.setFocus(focusIdx, performance.now() + (reduce ? 0 : 1300));
    }
    globes.push(bannerGlobe);
  }

  /* ---- big pointing globe ---- */
  var big = document.getElementById("locGlobeBig"), stage = document.querySelector(".loc-globe-stage");
  if (big && big.getContext && pins.length) {
    var G = new Globe(big, { pointer: true, labels: true });
    globes.push(G);
    var card = stage.querySelector(".loc-globe-card"), items = Array.prototype.slice.call(stage.querySelectorAll(".loc-globe-item"));
    var bar = stage.querySelector(".loc-globe-progress i");
    var auto = !reduce, pausedUntil = 0, cycleMs = 4200, lastSwitch = 0, cur = -1;
    function show(i, now, user) {
      cur = i; G.setFocus(i, now); lastSwitch = now;
      if (user) pausedUntil = now + 9000;
      items.forEach(function (it, n) { it.classList.toggle("on", n === i); it.setAttribute("aria-pressed", n === i); });
      var pin = pins[i];
      card.querySelector("b").textContent = pin.name;
      card.querySelector("span").textContent = pin.cities || "";
      card.querySelector("em").textContent = pin.count + (pin.count === 1 ? " location" : " locations");
      var a = card.querySelector("a"); a.setAttribute("href", "#region-" + pin.id); a.setAttribute("data-goto-region", pin.id);
      card.classList.remove("pop"); void card.offsetWidth; card.classList.add("pop");
    }
    items.forEach(function (it, n) {
      it.addEventListener("click", function () { show(n, performance.now(), true); });
      it.addEventListener("mouseenter", function () { pausedUntil = performance.now() + 9000; });
    });
    // drag to turn, click a pin to point at it
    var down = null;
    big.addEventListener("pointerdown", function (e) { down = { x: e.clientX, y: e.clientY, rot: G.rot, moved: false }; big.setPointerCapture(e.pointerId); });
    big.addEventListener("pointermove", function (e) {
      if (!down) { big.style.cursor = G.pinAt(e.offsetX, e.offsetY) >= 0 ? "pointer" : "grab"; return; }
      var dx = e.clientX - down.x;
      if (Math.abs(dx) > 4) { down.moved = true; G.dragging = true; G.targetRot = null; G.rot = down.rot - dx / (big.clientWidth * .4); pausedUntil = performance.now() + 9000; big.style.cursor = "grabbing"; }
    });
    big.addEventListener("pointerup", function (e) {
      if (down && !down.moved) { var i = G.pinAt(e.offsetX, e.offsetY); if (i >= 0) show(i, performance.now(), true); }
      if (down && down.moved && cur >= 0) { G.targetRot = null; G.dragging = false; }
      down = null;
    });
    G.tick = function (now) {
      if (cur < 0) show(hubIdx >= 0 ? hubIdx : 0, now, false);
      var paused = now < pausedUntil;
      if (auto && !paused && now - lastSwitch > cycleMs) show((cur + 1) % pins.length, now, false);
      if (bar) bar.style.transform = "scaleX(" + (paused || !auto ? 0 : Math.min(1, (now - lastSwitch) / cycleMs)).toFixed(3) + ")";
      // card follows the marker; hidden while the region is behind the globe
      if (G.marker && G.targetRot != null) {
        var w = big.clientWidth, x = G.marker.x, y = G.marker.y;
        card.style.setProperty("--x", x + "px"); card.style.setProperty("--y", y + "px");
        card.classList.toggle("left", x > w * .55);
        card.classList.add("show");
      } else card.classList.remove("show");
    };
  }

  if (!globes.length) return;
  function resizeAll() { globes.forEach(function (g) { g.resize(); }); }
  window.addEventListener("resize", resizeAll);
  var last = performance.now(), vis = new Map();
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (en) { en.forEach(function (e) { vis.set(e.target, e.isIntersecting); }); });
    globes.forEach(function (g, i) { io.observe(i === 0 && small ? small : big); });
  }
  (function loop(now) {
    var dt = Math.min(64, now - last); last = now;
    if (!document.hidden) globes.forEach(function (g) {
      var el = g === globes[0] && small ? small : big;
      if (vis.size && vis.get(el) === false) return;
      if (g.tick) g.tick(now);
      g.draw(reduce ? 0 : now, reduce ? 0 : dt);
    });
    requestAnimationFrame(loop);
  })(last);
})();
