/* Online Pooja – “Find Your Time”: live India time and the chosen city's time, and when a morning ritual in India falls there.
   Cities come from admin → Locations → Cities (time zone). With no city chosen, the visitor's own device time zone is used. */
(function () {
  "use strict";
  var box = document.getElementById("opTime");
  if (!box || !window.Intl) return;
  var sel = document.getElementById("opTimeCity"), ist = document.getElementById("opTimeIst"),
      you = document.getElementById("opTimeYou"), lbl = document.getElementById("opTimeYouLbl"),
      note = document.getElementById("opTimeNote"), istHour = +box.getAttribute("data-ist-hour") || 7,
      device = Intl.DateTimeFormat().resolvedOptions().timeZone;

  function fmt(d, tz, withDay) {
    var o = { hour: "numeric", minute: "2-digit", timeZone: tz };
    if (withDay) o.weekday = "short";
    try { return new Intl.DateTimeFormat("en-US", o).format(d); } catch (e) { return "--:--"; }
  }
  function dayKey(d, tz) { return new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(d); }

  /* preselect the visitor's own city when one of ours shares their time zone */
  if (device && sel) {
    for (var i = 0; i < sel.options.length; i++) if (sel.options[i].value === device) { sel.selectedIndex = i; break; }
  }

  function render() {
    var tz = (sel && sel.value) || device || "Asia/Kolkata",
        name = sel && sel.value ? sel.options[sel.selectedIndex].text : (lbl.getAttribute("data-you") || lbl.textContent || "Your time");
    var now = new Date();
    ist.textContent = fmt(now, "Asia/Kolkata");
    you.textContent = fmt(now, tz);
    lbl.textContent = name;
    /* tomorrow's ritual at istHour:00 IST (IST is UTC+5:30, no daylight saving) */
    var istToday = dayKey(now, "Asia/Kolkata").split("-");
    var ritual = new Date(Date.UTC(+istToday[0], +istToday[1] - 1, +istToday[2] + 1, istHour - 5, -30));
    var there = fmt(ritual, tz), sameDay = dayKey(ritual, tz) === dayKey(ritual, "Asia/Kolkata");
    var hourTxt = istHour > 12 ? (istHour - 12) + ":00 PM" : istHour + ":00 AM";
    /* words: admin → Website Pages → Online Pooja → “Find Your Time” → Small words */
    var esc = function (t) { var d = document.createElement("div"); d.textContent = t; return d.innerHTML; };
    var w = function (k, d) { return note.getAttribute("data-" + k) || d; };
    var day = sameDay ? "" : " <b>" + esc(dayKey(ritual, tz) < dayKey(ritual, "Asia/Kolkata") ? w("before", "(the day before)") : w("after", "(the next day)")) + "</b>";
    note.innerHTML = esc(w("note", "A homam at {ist} in India is at {there}{day} in {place}."))
      .replace("{ist}", "<b>" + esc(hourTxt) + "</b>").replace("{there}", "<b>" + esc(there) + "</b>")
      .replace("{day}", day).replace("{place}", esc(sel && sel.value ? name : w("zone", "your time zone")));
  }
  if (sel) sel.addEventListener("change", render);
  render();
  setInterval(render, 20000);
})();
