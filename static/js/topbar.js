/* Top bar: live IST + local clock, and the currency switcher.
   Prices are written in ₹ as <span class="money" data-inr="11501.00">; this file shows them in the chosen currency. */
(function () {
  "use strict";
  var tz = "";
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) {}

  /* ---------- Clocks ---------- */
  var ist = document.getElementById("clockIST"), istDate = document.getElementById("clockISTDate"),
      local = document.getElementById("clockLocal"), localLabel = document.getElementById("clockLocalLabel");
  var timeOpts = { hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: true };
  function fmt(d, zone) {
    var o = {}; for (var k in timeOpts) o[k] = timeOpts[k];
    if (zone) o.timeZone = zone;
    try { return d.toLocaleTimeString("en-US", o); } catch (e) { return d.toLocaleTimeString(); }
  }
  if (localLabel && tz) {
    var place = tz.split("/").pop().replace(/_/g, " ");
    if (tz === "Asia/Kolkata" || tz === "Asia/Calcutta") place = "India";
    localLabel.innerHTML = "";
    localLabel.appendChild(document.createTextNode(localLabel.getAttribute("data-label") || "Local"));
    var pl = document.createElement("span"); pl.className = "tb-place"; pl.textContent = " (" + place + ")"; localLabel.appendChild(pl);
    localLabel.parentElement.title = (localLabel.parentElement.title || "Your local time") + " – " + tz.replace(/_/g, " ");
  }
  /* each digit rolls in when it changes (only the changed ones move) */
  function setTime(el, text) {
    var old = el._t || "";
    if (old === text) return;
    if (old.length !== text.length) { el.innerHTML = ""; old = ""; }
    if (!el.children.length) {
      el.textContent = "";
      for (var i = 0; i < text.length; i++) { var c = document.createElement("span"); c.className = "tb-ch"; el.appendChild(c); }
    }
    for (var j = 0; j < text.length; j++) {
      var ch = el.children[j];
      if (old[j] !== text[j]) {
        ch.textContent = text[j];
        if (old) { ch.classList.remove("tb-roll"); void ch.offsetWidth; ch.classList.add("tb-roll"); }
      }
    }
    el._t = text;
  }
  function tick() {
    var now = new Date();
    if (ist) setTime(ist, fmt(now, "Asia/Kolkata"));
    if (istDate) {
      try { istDate.textContent = now.toLocaleDateString("en-GB", { timeZone: "Asia/Kolkata", weekday: "short", day: "numeric", month: "short" }) + " ·"; } catch (e) {}
    }
    if (local) setTime(local, fmt(now));
  }
  if (ist || local) { tick(); setInterval(tick, 1000); }

  /* ---------- Currency ---------- */
  var cfgEl = document.getElementById("currencyConfig");
  if (!cfgEl) return;
  var cfg; try { cfg = JSON.parse(cfgEl.textContent); } catch (e) { return; }
  var rates = cfg.rates || { INR: 1 }, symbols = {}, names = {};
  (cfg.currencies || []).forEach(function (c) { symbols[c.code] = c.symbol; names[c.code] = c.label; });
  var KEY = "hp_currency";

  function guess() {   /* first visit: ₹, unless admin turned on “pick the currency from the visitor's location” */
    if (!cfg.auto_pick) return "INR";
    if (/^Asia\/(Kolkata|Calcutta)$/.test(tz)) return "INR";
    if (/^Europe\/(London|Belfast|Guernsey|Jersey|Isle_of_Man)$/.test(tz)) return "GBP";
    if (tz === "Asia/Singapore") return "SGD";
    if (/^Australia\//.test(tz)) return "AUD";
    if (/^Canada\/|^America\/(Toronto|Vancouver|Edmonton|Winnipeg|Halifax|St_Johns|Regina|Montreal|Calgary|Moncton|Whitehorse|Yellowknife|Iqaluit)$/.test(tz)) return "CAD";
    if (tz === "Asia/Dubai") return "AED";
    if (/^Asia\/(Kuala_Lumpur|Kuching)$/.test(tz)) return "MYR";
    if (/^(America|US|Canada)\//.test(tz) || tz === "Pacific/Honolulu") return "USD";
    if (/^(Australia|Asia|Europe|Africa|Pacific)\//.test(tz)) return "USD";   /* other countries: US dollar as the common reference */
    return "INR";
  }
  var cur;
  try { cur = localStorage.getItem(KEY); } catch (e) {}
  if (!rates[cur]) cur = guess();
  if (!rates[cur]) cur = "INR";

  function format(inr, code, dec) {
    var v = Number(inr) * (rates[code] || 1), places = dec ? 2 : 0;
    if (code === "INR") return "₹" + v.toLocaleString("en-IN", { minimumFractionDigits: places, maximumFractionDigits: places });
    return "≈ " + (symbols[code] || code + " ") + v.toLocaleString("en-US", { minimumFractionDigits: places, maximumFractionDigits: places });
  }
  function render(root) {
    var list = (root || document).querySelectorAll(".money");
    if (root && root.classList && root.classList.contains("money")) list = [root];
    Array.prototype.forEach.call(list, function (el) {
      var inr = el.getAttribute("data-inr"); if (inr === null || inr === "") return;
      el.textContent = format(inr, cur, el.getAttribute("data-dec"));
      if (cur === "INR") el.removeAttribute("title"); else el.title = "You pay " + format(inr, "INR", el.getAttribute("data-dec")) + " – the foreign amount is approximate";
    });
    Array.prototype.forEach.call(document.querySelectorAll(".inr-note"), function (n) {
      n.hidden = cur === "INR";
      var nm = n.querySelector(".cur-name"); if (nm) nm.textContent = names[cur] || cur;
    });
  }
  window.HPMoney = { render: render, format: function (inr, dec) { return format(inr, cur, dec); }, current: function () { return cur; } };

  var sel = document.getElementById("currencySelect");
  if (sel) {
    sel.value = cur;
    sel.addEventListener("change", function () {
      cur = sel.value;
      try { localStorage.setItem(KEY, cur); } catch (e) {}
      render();
    });
  }
  render();
})();
