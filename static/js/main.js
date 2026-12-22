/* Homam & Pooja Services – site interactions & animations */
(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ---------- Page loader ---------- */
  function hideLoader() { var l = $("#pageLoader"); if (l) l.classList.add("done"); }
  if (document.readyState !== "loading") setTimeout(hideLoader, 250);
  else document.addEventListener("DOMContentLoaded", function () { setTimeout(hideLoader, 250); });
  setTimeout(hideLoader, 1200);

  /* ---------- Header shadow, progress bar, back-to-top ---------- */
  var header = $("#siteHeader"), progress = $("#scrollProgress"), toTop = $("#backToTop");
  function onScroll() {
    var y = window.scrollY, h = document.documentElement.scrollHeight - window.innerHeight;
    if (header) header.classList.toggle("scrolled", y > 20);
    if (progress) progress.style.width = (h > 0 ? (y / h) * 100 : 0) + "%";
    if (toTop) toTop.classList.toggle("show", y > 500);
    parallax(y);
  }
  /* page banner picture drifts slower than the page (parallax) */
  var bannerBg = $(".page-banner-bg"), still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var ticking = false;
  function parallax(y) {
    if (!bannerBg || still || ticking || y > bannerBg.parentElement.offsetHeight + 200) return;
    ticking = true;
    requestAnimationFrame(function () { bannerBg.style.translate = "0 " + (y * 0.18).toFixed(1) + "px";   /* translate, so the slow zoom (transform) keeps running */ ticking = false; });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  if (toTop) toTop.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: "smooth" }); });

  /* ---------- Mobile menu ---------- */
  var toggle = $("#navToggle"), nav = $("#mainNav");
  if (toggle && nav) {
    var setMenu = function (open) {
      toggle.classList.toggle("open", open); nav.classList.toggle("open", open);
      document.body.classList.toggle("nav-open", open);   /* dims the page behind the phone menu */
    };
    toggle.addEventListener("click", function () { setMenu(!nav.classList.contains("open")); });
    /* tap outside the menu (on the dimmed page) closes it */
    document.addEventListener("click", function (e) {
      if (nav.classList.contains("open") && !e.target.closest("#mainNav, #navToggle")) setMenu(false);
    });
    $$(".has-drop > .nav-link, .has-mega > .nav-link", nav).forEach(function (a) {
      a.addEventListener("click", function (e) {
        /* desktop: Services opens its page (its list shows on hover); Locations opens its menu on click */
        if (window.innerWidth > 991 && a.parentElement.classList.contains("has-drop")) return;
        e.preventDefault();
        if (window.innerWidth <= 991) { a.parentElement.classList.toggle("sub-open"); return; }
        var li = a.parentElement, was = li.classList.contains("mega-open");
        $$(".mega-open", nav).forEach(function (o) { o.classList.remove("mega-open"); });
        if (!was) li.classList.add("mega-open");
      });
    });
  }

  document.addEventListener("click", function (e) {
    if (!e.target.closest(".has-mega, .has-drop")) $$(".mega-open").forEach(function (o) { o.classList.remove("mega-open"); });
  });

  /* ---------- Mega menu: country accordion ---------- */
  $$(".country-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      /* Figma: only the chosen country and its cities show. Clicking it lists all countries; picking one shows its cities. */
      var tab = btn.parentElement, box = tab.closest(".mega-locations");
      if (tab.classList.contains("open") && !box.classList.contains("choosing")) { box.classList.add("choosing"); return; }
      $$(".country-tab").forEach(function (t) { t.classList.remove("open"); });
      tab.classList.add("open");
      box.classList.remove("choosing");
    });
  });

  /* ---------- Mega menu: pick a city, then a service → that city's page for that service ---------- */
  var cityPicks = $$(".city-pick");
  cityPicks.forEach(function (a) {
    if (a.pathname === location.pathname) a.classList.add("selected");   // on a city page: that city is chosen
    a.addEventListener("click", function (e) {
      e.preventDefault();   // a city only gets chosen; the service clicked next opens the page
      cityPicks.forEach(function (o) { o.classList.remove("selected"); });
      a.classList.add("selected");
    });
  });
  $$(".mega-cats a[data-cat]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      var city = document.querySelector(".city-pick.selected");
      if (!city) return;   // no city chosen: the service's own page
      e.preventDefault();
      location.href = city.pathname + "?category=" + encodeURIComponent(a.getAttribute("data-cat"));
    });
  });

  /* ---------- Scroll reveal (every [data-anim] on every page) ---------- */
  var animated = $$("[data-anim]");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      /* items that come into view together appear one after another (cards row by row) */
      var batch = 0;
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, fixed = el.hasAttribute("data-delay") && !el.classList.contains("service-card");
        var d = Math.min(fixed ? parseInt(el.getAttribute("data-delay"), 10) || 0 : batch++ * 110, 600);
        el.style.transitionDelay = d + "ms";
        el.classList.add("in");
        setTimeout(function () { el.style.transitionDelay = ""; }, d + 1000);
        io.unobserve(el);
      });
    }, { threshold: 0.2, rootMargin: "0px 0px -14% 0px" });
    animated.forEach(function (el) { io.observe(el); });
    /* safety pass: a jump (anchor link, fast scroll, reload mid-page) can skip an element past the view without
       it ever counting as “in view” – reveal anything that is already in or above the view */
    var sweepQueued = false;
    function sweep() {
      sweepQueued = false;
      var line = window.innerHeight * 0.6;
      animated.forEach(function (el) {
        if (!el.classList.contains("in") && el.getBoundingClientRect().top < line) { el.classList.add("in"); io.unobserve(el); }
      });
    }
    window.addEventListener("scroll", function () {
      if (!sweepQueued) { sweepQueued = true; setTimeout(sweep, 180); }
    }, { passive: true });
    window.addEventListener("load", function () { setTimeout(sweep, 400); });
  } else {
    animated.forEach(function (el) { el.classList.add("in"); });
  }

  /* ---------- Counters: the real number is already in the page; it counts up from 0 when the stats
     come into view and always ends on the full number (never left showing 0) ---------- */
  function runCounter(el) {
    if (el._running) return;
    el._running = true;
    var raw = String(el.getAttribute("data-target") || "");
    var target = parseInt(raw.replace(/[^\d]/g, ""), 10) || 0;
    var suffix = (raw.match(/[^\d,.]*$/) || [""])[0];   // keeps a trailing “+” or “ Vedas”
    var start = null, dur = 2600;
    el.classList.remove("counted");
    function step(ts) {
      if (!start) start = ts;
      var p = Math.min((ts - start) / dur, 1), eased = 1 - Math.pow(1 - p, 4);
      el.textContent = Math.floor(target * eased).toLocaleString("en-IN") + suffix;
      if (p < 1) requestAnimationFrame(step);
      else { el.textContent = target.toLocaleString("en-IN") + suffix; el.classList.add("counted"); el._running = false; }
    }
    requestAnimationFrame(step);
  }
  var counters = $$(".counter");
  if (counters.length && "IntersectionObserver" in window) {
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { runCounter(en.target); co.unobserve(en.target); }
      });
    }, { threshold: 0.3 });
    counters.forEach(function (c) { co.observe(c); });
  } else counters.forEach(runCounter);

  /* ---------- Hero slider ---------- */
  var hero = $("#heroSlider");
  if (hero) {
    var slides = $$(".hero-slide", hero), dots = $$(".hero-dots button", hero), idx = 0, timer;
    /* slow crossfade: the old slide stays underneath and fades away while the new one fades in on top */
    function go(n) {
      n = (n + slides.length) % slides.length;
      if (n === idx) return;
      var old = slides[idx];
      slides.forEach(function (s) { s.classList.remove("leaving"); });
      old.classList.remove("active"); old.classList.add("leaving");
      if (dots[idx]) dots[idx].classList.remove("active");
      idx = n;
      slides[idx].classList.add("active"); if (dots[idx]) dots[idx].classList.add("active");
      clearTimeout(old._leaveTimer);
      old._leaveTimer = setTimeout(function () { old.classList.remove("leaving"); }, 1900);
    }
    function auto() { clearInterval(timer); if (slides.length > 1) timer = setInterval(function () { go(idx + 1); }, 6000); }
    var prev = $(".hero-arrow.prev", hero), next = $(".hero-arrow.next", hero);
    if (prev) prev.addEventListener("click", function () { go(idx - 1); auto(); });
    if (next) next.addEventListener("click", function () { go(idx + 1); auto(); });
    dots.forEach(function (d, i) { d.addEventListener("click", function () { go(i); auto(); }); });
    var sx = null;
    hero.addEventListener("touchstart", function (e) { sx = e.touches[0].clientX; }, { passive: true });
    hero.addEventListener("touchend", function (e) {
      if (sx === null) return; var dx = e.changedTouches[0].clientX - sx;
      if (Math.abs(dx) > 50) { go(idx + (dx < 0 ? 1 : -1)); auto(); } sx = null;
    });
    auto();
  }

  /* ---------- Reviews slider ---------- */
  $$(".review-slider").forEach(function (s) {
    var track = $(".review-track", s);
    function by(dir) { var card = $(".review-card", track); track.scrollBy({ left: dir * ((card ? card.offsetWidth : 300) + 22), behavior: "smooth" }); }
    var p = $(".rs-arrow.prev", s), n = $(".rs-arrow.next", s);
    if (p) p.addEventListener("click", function () { by(-1); });
    if (n) n.addEventListener("click", function () { by(1); });
    setInterval(function () {
      if (track.matches(":hover")) return;
      if (track.scrollLeft + track.clientWidth >= track.scrollWidth - 5) track.scrollTo({ left: 0, behavior: "smooth" }); else by(1);
    }, 4000);
  });

  /* ---------- Videos: play inline ---------- */
  $$(".video-frame.playable").forEach(function (f) {
    var btn = $(".play-btn", f);
    if (!btn) return;
    btn.addEventListener("click", function (e) {
      e.preventDefault();
      if (f.dataset.embed) f.innerHTML = '<iframe src="' + f.dataset.embed + '?autoplay=1&rel=0" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>';
      else if (f.dataset.file) f.innerHTML = '<video src="' + f.dataset.file + '" controls autoplay playsinline></video>';
    });
  });

  /* ---------- Gallery lightbox ---------- */
  var lb = $("#lightbox");
  if (lb) {
    var all = $$(".gallery-item"), items = all, img = $("img", lb), cap = $(".lb-cap", lb), cur = 0;
    // only the photos left visible by the gallery filter, with their caption
    function show(i) { cur = (i + items.length) % items.length; img.src = items[cur].getAttribute("href"); img.alt = ($("img", items[cur]) || {}).alt || "";
      if (cap) cap.textContent = items[cur].getAttribute("data-caption") || ""; lb.classList.add("open"); document.body.style.overflow = "hidden"; }
    function close() { lb.classList.remove("open"); document.body.style.overflow = ""; }
    all.forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault();
      items = all.filter(function (x) { return !x.closest("[hidden]"); }); show(items.indexOf(a)); }); });
    $(".lb-close", lb).addEventListener("click", close);
    $(".lb-prev", lb).addEventListener("click", function () { show(cur - 1); });
    $(".lb-next", lb).addEventListener("click", function () { show(cur + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) close(); });
    document.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("open")) return;
      if (e.key === "Escape") close(); if (e.key === "ArrowLeft") show(cur - 1); if (e.key === "ArrowRight") show(cur + 1);
    });
  }

  /* ---------- Toasts ---------- */
  function toast(msg, type) {
    var stack = $("#toastStack"); if (!stack) return;
    var t = document.createElement("div");
    t.className = "toast toast-" + (type || "success");
    t.innerHTML = '<span class="ms" aria-hidden="true">' + (type === "error" ? "error" : "check_circle") + "</span>" + msg;
    stack.appendChild(t);
    setTimeout(function () { t.remove(); }, 5200);
  }
  setTimeout(function () { $$(".toast").forEach(function (t) { t.remove(); }); }, 5500);

  /* ---------- Add to cart (AJAX on cards) ---------- */
  $$("form.js-add-cart").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var btn = $("button", form), html = btn.innerHTML;
      btn.disabled = true; btn.innerHTML = '<span class="ms" aria-hidden="true">hourglass_top</span>'; btn.appendChild(document.createTextNode(document.body.getAttribute("data-adding") || "Adding…"));
      fetch(form.action, { method: "POST", body: new FormData(form), headers: { "X-Requested-With": "XMLHttpRequest" } })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (d.redirect) { window.location.href = d.redirect; return; }
          var badge = $("#cartBadge");
          if (badge) { badge.textContent = d.count; badge.classList.remove("hide"); badge.classList.remove("bump"); void badge.offsetWidth; badge.classList.add("bump"); }
          btn.innerHTML = '<span class="ms" aria-hidden="true">check</span>'; btn.appendChild(document.createTextNode(document.body.getAttribute("data-added") || "Added"));
          var vc = document.createElement("a"); vc.href = "/cart/"; vc.style.cssText = "color:#9B0E07;font-weight:600"; vc.textContent = document.body.getAttribute("data-view-cart") || "View cart";
          var msg = document.createElement("span"); msg.textContent = d.message; toast(msg.innerHTML + ' – ' + vc.outerHTML);
          setTimeout(function () { btn.innerHTML = html; btn.disabled = false; }, 1800);
        })
        .catch(function () { form.submit(); });
    });
  });

  /* ---------- Service filters ---------- */
  var range = $("#priceRange"), out = $("#priceOut");
  if (range && out) range.addEventListener("input", function () {
    var m = $(".money", out) || out;
    m.dataset.inr = range.value; m.textContent = "₹" + Number(range.value).toLocaleString("en-IN");
    if (window.HPMoney) window.HPMoney.render(out);
  });
  $$(".mode-toggle label").forEach(function (l) {
    /* one click = select; clicking the selected mode again clears it. We set the radio ourselves
       (the browser's own label→radio click used to run this twice and undo the choice). */
    l.addEventListener("click", function (e) {
      e.preventDefault();
      var input = $("input", l), wasOn = input.checked;
      $$(".mode-toggle label").forEach(function (x) { x.classList.remove("on"); $("input", x).checked = false; });
      if (!wasOn) { input.checked = true; l.classList.add("on"); }
    });
  });

  /* ---------- Service detail: packages & thumbnails ---------- */
  $$(".package input").forEach(function (inp) {
    inp.addEventListener("change", function () {
      $$(".package").forEach(function (p) { p.classList.remove("on"); });
      inp.parentElement.classList.add("on");
      var price = $("#productPrice"); if (price) { price.innerHTML = '<span class="money" data-inr="' + inp.dataset.price.replace(/,/g, "") + '">₹' + inp.dataset.price + "</span>"; if (window.HPMoney) window.HPMoney.render(price); price.animate([{ transform: "scale(1.15)" }, { transform: "scale(1)" }], 300); }
    });
  });
  $$(".product-thumbs button").forEach(function (b) {
    b.addEventListener("click", function () {
      $$(".product-thumbs button").forEach(function (x) { x.classList.remove("active"); });
      b.classList.add("active"); var m = $("#productMainImg"); if (m) m.src = b.dataset.src;
    });
  });

  /* ---------- Subtle 3D tilt on cards (desktop only) ---------- */
  if (window.matchMedia("(hover: hover) and (min-width: 1081px)").matches) {
    $$(".arch-card, .info-card, .mantra-card, .principle-card, .feature-box, .contact-card").forEach(function (card) {
      card.addEventListener("mousemove", function (e) {
        var r = card.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        card.style.transform = "translateY(-10px) perspective(900px) rotateX(" + (-y * 6) + "deg) rotateY(" + (x * 6) + "deg)";
      });
      card.addEventListener("mouseleave", function () { card.style.transform = ""; });
    });
  }
})();

/* Services: collapsible filter on small screens */
(function () {
  var head = document.getElementById("filterHead");
  if (head) head.addEventListener("click", function () { head.closest(".filters").classList.toggle("open"); });
})();

/* Enquiry forms (form.js-validate): strict checks that mirror core/forms.py.
   Name accepts letters & spaces only, Phone accepts digits only – other keys are blocked while typing. */
(function () {
  var today = new Date(); today.setHours(0, 0, 0, 0);
  var RULES = {
    name: function (v) {
      if (!v) return "Please enter your name.";
      if (!/^[A-Za-z]+( [A-Za-z]+)*$/.test(v)) return "Name can contain only letters (A–Z) and spaces.";
      if (v.replace(/ /g, "").length < 2) return "Name must be at least 2 letters.";
    },
    phone: function (v) {
      if (!v) return "Please enter your WhatsApp number.";
      if (!/^[0-9]+$/.test(v)) return "Phone number can contain only digits (0–9).";
      if (v.length < 6 || v.length > 13) return "Please enter the number without the country code (6 to 13 digits).";
    },
    email: function (v) {
      if (!v) return "Please enter your email address.";
      if (!/^[^\s@]+@[^\s@]+\.[A-Za-z]{2,}$/.test(v)) return "Enter a valid email address, e.g. name@example.com.";
    },
    pooja: function (v) {
      if (!v) return "Please enter the pooja / homam name.";
      if (v.length < 3 || !/^[A-Za-z][A-Za-z &()'\-]*$/.test(v)) return "Enter a pooja name using letters (at least 3).";
    },
    date: function (v) {
      if (!v) return "Please choose a preferred date.";
      var d = new Date(v + "T00:00:00");
      if (isNaN(d)) return "Choose a valid date.";
      if (d < today) return "Preferred date cannot be in the past.";
    },
    contact: function (v) {     // Events → Never Miss a Sacred Event: a WhatsApp number or an email
      if (!v) return "Please enter your WhatsApp number or email.";
      if (v.indexOf("@") > -1) { if (!/^[^\s@]+@[^\s@]+\.[A-Za-z]{2,}$/.test(v)) return "Enter a valid email address, e.g. name@example.com."; return; }
      var d = v.replace(/ /g, "");
      if (!/^\+?[0-9]+$/.test(d)) return "Enter a WhatsApp number (digits only, + allowed at the start) or an email address.";
      var n = d.replace(/^\+/, "").length;
      if (n < 10 || n > 15) return "WhatsApp number must be 10 to 15 digits, with the country code.";
    },
    country: function (v) { if (!v) return "Please choose your country."; },
    message: function (v) {
      if (!v) return "Please type your message.";
      if (v.length < 10) return "Message must be at least 10 characters.";
    }
  };
  // Enquiry form: choosing a country picks its calling code (the visitor can still change it)
  Array.prototype.forEach.call(document.querySelectorAll("form.js-validate select[name='country']"), function (sel) {
    sel.addEventListener("change", function () {
      var code = sel.form.querySelector("select[name='phone_code']");
      if (!code) return;
      for (var i = 0; i < code.options.length; i++) {
        if (code.options[i].text.replace(/^[+][0-9]+[ ]+/, "") === sel.value) {
          code.selectedIndex = i; code.dispatchEvent(new Event("change", { bubbles: true })); break;
        }
      }
    });
  });
  // Characters each field may contain while typing
  var FILTERS = { name: /[^A-Za-z ]/g, phone: /[^0-9]/g, pooja: /[^A-Za-z &()'\-]/g, contact: /[^A-Za-z0-9@._%+\- ]/g };

  function check(input) {
    var rule = input.dataset.rule, field = input.closest(".field");
    if (!rule || !RULES[rule]) return true;
    var value = input.value.trim().replace(/\s+/g, " ");
    var error = RULES[rule](value) || "";
    var box = field && field.querySelector(".field-error");
    if (field) field.classList.toggle("has-error", !!error);
    if (box) box.textContent = error;
    input.setAttribute("aria-invalid", error ? "true" : "false");
    return !error;
  }

  document.querySelectorAll("form.js-validate").forEach(function (form) {
    var inputs = form.querySelectorAll("[data-rule]");
    inputs.forEach(function (input) {
      var filter = FILTERS[input.dataset.rule];
      if (filter) {
        input.addEventListener("input", function () {
          var clean = input.value.replace(filter, "");
          if (input.dataset.rule !== "phone") clean = clean.replace(/^ +/, "").replace(/ {2,}/g, " ");
          if (clean !== input.value) input.value = clean;
          if (input.closest(".field.has-error")) check(input);
        });
        input.addEventListener("keypress", function (e) {   // block the key before it appears
          if (e.key.length === 1 && e.key.replace(filter, "") === "") e.preventDefault();
        });
      } else {
        input.addEventListener("input", function () { if (input.closest(".field.has-error")) check(input); });
      }
      input.addEventListener("blur", function () { if (input.value) check(input); });
      if (input.tagName === "SELECT") input.addEventListener("change", function () { check(input); });
    });
    form.addEventListener("submit", function (e) {
      var firstBad = null;
      inputs.forEach(function (input) { if (!check(input) && !firstBad) firstBad = input; });
      if (firstBad) { e.preventDefault(); firstBad.focus(); }
    });
  });
})();

/* Dropdown lists in the site's colours (desktop). The browser's own list is
   painted blue by Windows and cannot be recoloured, so on mouse/keyboard
   devices a select.js-dropdown opens this list instead. The select itself
   stays as the closed box and still holds the value for the form; phones
   keep their own picker. */
(function () {
  if (!window.matchMedia || !matchMedia("(hover: hover) and (pointer: fine)").matches) return;
  var openOne = null;
  function close() {
    if (!openOne) return;
    openOne.list.remove(); openOne.sel.setAttribute("aria-expanded", "false");
    openOne = null;
  }
  function choose(sel, i) {
    close();
    if (sel.selectedIndex !== i) {
      sel.selectedIndex = i;
      sel.dispatchEvent(new Event("change", { bubbles: true }));
    }
    sel.focus();
  }
  function open(sel) {
    close();
    var list = document.createElement("ul");
    list.className = "nice-list";
    list.setAttribute("role", "listbox");
    var r = sel.getBoundingClientRect();
    list.style.minWidth = r.width + "px";
    list.style.left = (r.left + window.scrollX) + "px";
    list.style.top = (r.bottom + window.scrollY + 4) + "px";
    var active = sel.selectedIndex < 0 ? 0 : sel.selectedIndex;
    Array.prototype.forEach.call(sel.options, function (opt, i) {
      var li = document.createElement("li");
      li.textContent = opt.textContent;
      li.setAttribute("role", "option");
      if (i === sel.selectedIndex) { li.className = "is-selected"; li.setAttribute("aria-selected", "true"); }
      if (opt.disabled) li.classList.add("is-disabled");
      li.addEventListener("mousedown", function (e) { e.preventDefault(); if (!opt.disabled) choose(sel, i); });
      li.addEventListener("mousemove", function () { setActive(i); });
      list.appendChild(li);
    });
    document.body.appendChild(list);
    // open upwards if there is no room below
    var lh = list.offsetHeight;
    if (r.bottom + lh + 8 > window.innerHeight && r.top > lh + 8) list.style.top = (r.top + window.scrollY - lh - 4) + "px";
    openOne = { sel: sel, list: list, active: active };
    sel.setAttribute("aria-expanded", "true");
    setActive(active, true);
  }
  function setActive(i, scroll) {
    if (!openOne) return;
    var items = openOne.list.children;
    if (items[openOne.active]) items[openOne.active].classList.remove("is-active");
    openOne.active = Math.max(0, Math.min(items.length - 1, i));
    var li = items[openOne.active];
    li.classList.add("is-active");
    if (scroll) li.scrollIntoView({ block: "nearest" });
  }
  document.querySelectorAll("select.js-dropdown").forEach(function (sel) {
    sel.setAttribute("aria-haspopup", "listbox");
    sel.setAttribute("aria-expanded", "false");
    sel.addEventListener("mousedown", function (e) {
      e.preventDefault(); sel.focus();
      if (openOne && openOne.sel === sel) close(); else open(sel);
    });
    sel.addEventListener("keydown", function (e) {
      var isOpen = openOne && openOne.sel === sel;
      if (!isOpen) {
        if (e.key === " " || e.key === "Enter" || (e.altKey && e.key === "ArrowDown")) { e.preventDefault(); open(sel); }
        return;
      }
      if (e.key === "ArrowDown") { e.preventDefault(); setActive(openOne.active + 1, true); }
      else if (e.key === "ArrowUp") { e.preventDefault(); setActive(openOne.active - 1, true); }
      else if (e.key === "Home") { e.preventDefault(); setActive(0, true); }
      else if (e.key === "End") { e.preventDefault(); setActive(sel.options.length - 1, true); }
      else if (e.key === "Enter" || e.key === " ") { e.preventDefault(); if (!sel.options[openOne.active].disabled) choose(sel, openOne.active); }
      else if (e.key === "Escape" || e.key === "Tab") { if (e.key === "Escape") e.preventDefault(); close(); }
    });
    sel.addEventListener("blur", function () { setTimeout(function () { if (openOne && openOne.sel === sel && document.activeElement !== sel) close(); }, 0); });
  });
  document.addEventListener("mousedown", function (e) { if (openOne && !openOne.list.contains(e.target) && e.target !== openOne.sel) close(); });
  window.addEventListener("resize", close);
  window.addEventListener("scroll", function () { if (openOne) close(); }, { passive: true });
})();

/* Old shared links to the former policy popups (…/#privacy-policy) open the policy's own page (/privacy-policy/) */
(function () {
  var slug = location.hash.slice(1);
  if (!/^[a-z0-9-]+$/.test(slug)) return;
  var link = document.querySelector(".site-footer a[href='/" + slug + "/']");
  if (link) location.replace(link.getAttribute("href"));
})();

/* Language switcher: icon names (Material Symbols ligatures like “call”, “event”) must not be translated */
(function () {
  function mark(root) {
    (root.querySelectorAll ? root : document).querySelectorAll(".ms, .material-symbols-outlined, .material-icons").forEach(function (el) {
      el.classList.add("notranslate"); el.setAttribute("translate", "no");
    });
  }
  mark(document);
  if (window.MutationObserver) new MutationObserver(function (list) {
    list.forEach(function (m) { m.addedNodes.forEach(function (n) { if (n.nodeType === 1) { if (n.matches(".ms")) { n.classList.add("notranslate"); } mark(n); } }); });
  }).observe(document.body, { childList: true, subtree: true });
})();
