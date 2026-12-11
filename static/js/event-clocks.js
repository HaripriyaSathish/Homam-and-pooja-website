/* Events page – “Join from Anywhere”: live analogue + digital clocks, one per time zone (data-tz on each .evt-clock). */
(function () {
  var clocks = document.querySelectorAll("#evClocks .evt-clock[data-tz]");
  if (!clocks.length || !window.Intl) return;
  function parts(tz) {
    var f = new Intl.DateTimeFormat("en-GB", { timeZone: tz, hour: "numeric", minute: "numeric", second: "numeric", hourCycle: "h23" });
    var o = {}; f.formatToParts(new Date()).forEach(function (p) { o[p.type] = +p.value; }); return o;
  }
  function tick() {
    clocks.forEach(function (c) {
      try {
        var tz = c.getAttribute("data-tz"), p = parts(tz);
        var h = c.querySelector(".h"), m = c.querySelector(".m"), s = c.querySelector(".s");
        h.style.transform = "rotate(" + ((p.hour % 12) * 30 + p.minute * .5) + "deg)";
        m.style.transform = "rotate(" + (p.minute * 6 + p.second * .1) + "deg)";
        s.style.transform = "rotate(" + p.second * 6 + "deg)";
        c.querySelector(".evt-digital").textContent = new Date().toLocaleTimeString("en-US", { timeZone: tz, hour: "numeric", minute: "2-digit" });
        c.classList.toggle("night", p.hour < 6 || p.hour >= 19);
      } catch (e) { /* unknown time zone typed in admin: leave that clock still */ }
    });
  }
  tick(); setInterval(tick, 1000);
})();
