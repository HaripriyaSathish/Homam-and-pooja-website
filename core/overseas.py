"""Information for customers outside India: time differences, the online steps and the FAQ shown on country and city pages.
Payment methods and Prasadam delivery come from admin → Website Settings (Overseas Customers)."""
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
RITUAL_START = time(7, 0)   # a typical morning Homam in Chennai, used for the “in your time” examples

ONLINE_STEPS = [
    ("shopping_cart", "Book online", "Choose the service and the number of Pandits, and pay online – or message us on WhatsApp."),
    ("edit_note", "Send Sankalpam details", "Names, gotram, nakshatram and rasi of the family members, and your prayer."),
    ("event_available", "Get the time & link", "We confirm the date and time in IST and in your local time, and send the Zoom or Google Meet link."),
    ("smart_display", "Join live", "Join from your phone, tablet or computer. The priest recites the Sankalpam in your names during the ritual."),
    ("local_shipping", "Prasadam & recording", "A recording is sent if someone cannot join live. Prasadam is couriered within India; families abroad receive the divine blessings."),
]

SANKALPAM_DETAILS = [
    ("badge", "Full names of everyone to be included"),
    ("family_restroom", "Gotram (family lineage) – if you don't know it, the priest uses Shiva Gotram"),
    ("star", "Nakshatram (birth star) and rasi of each person, if known"),
    ("volunteer_activism", "Your prayer or purpose for the ritual"),
    ("schedule", "Your city or time zone, so we can give you the time in your local time"),
]


def _words():
    """Time words: admin → Website Settings → Small words used on every page."""
    from .models import SiteSettings
    return SiteSettings.load()


def _hours(minutes, w=None):
    w = w or _words()
    h, m = divmod(abs(minutes), 60)
    half = "½" if m == 30 else (f" h {m} min" if m else "")
    unit = (w.word_t_hours or "hours") if (h != 1 or m) else (w.word_t_hour or "hour")
    return f"{h}{half} {unit}" if m in (0, 30) else f"{h}{half}"


def time_difference(tz_name, now=None):
    """{"zone", "diff_text", "example"} for a time zone, using today's offsets (so summer time is handled), or None."""
    try:
        zone = ZoneInfo(tz_name)
    except Exception:
        return None
    now = now or datetime.now(IST)
    offset = int((now.astimezone(zone).utcoffset() - now.utcoffset()).total_seconds() // 60)
    w = _words()
    if offset == 0:
        diff = w.word_t_same or "Same time as India"
    elif offset < 0:
        diff = (w.word_t_behind or "{hours} behind India").replace("{hours}", _hours(offset, w))
    else:
        diff = (w.word_t_ahead or "{hours} ahead of India").replace("{hours}", _hours(offset, w))
    start = datetime.combine(now.date(), RITUAL_START, IST)
    local = start.astimezone(zone)
    day = {-1: w.word_t_evening, 1: w.word_t_next_day}.get((local.date() - start.date()).days, "")
    clock = local.strftime("%I:%M %p").lstrip("0")
    h, m = divmod(abs(offset), 60)
    short = f"{h}{'½' if m == 30 else ''} h" if m in (0, 30) else f"{h}:{m:02d} h"
    return {"zone": tz_name, "offset": offset, "diff_text": diff, "diff_phrase": diff[0].lower() + diff[1:], "short": short,
            "local_start": clock + day}


def time_rows(cities):
    """One row per city with a time zone: [{"city", "diff_text", "local_start"}]."""
    rows = []
    for city in cities:
        info = time_difference(city.time_zone) if city.time_zone else None
        if info:
            rows.append({"city": city, **info})
    return rows


def country_faq(country, site, rows):
    """[(question, answer)] for a country page – built from real settings, so it changes when admin changes."""
    name = country.name
    the = "the " if name in ("USA", "UAE", "United Kingdom") else ""
    faq = [(f"Can I book a Homam or Pooja from {the}{name}?",
            f"Yes. Our Shastrigal perform the ritual in Chennai, India, and you join live on Zoom or Google Meet from {the}{name}. "
            "The Sankalpam is recited in your family's names, gotram and nakshatram, exactly as if you were there.")]
    if rows:
        first = rows[0]
        faq.append((f"What time will the Homam be in {the}{name}?",
                    f"{first['city'].name} is {first['diff_phrase']}. A Homam starting at 7:00 AM in Chennai is "
                    f"{first['local_start']} in {first['city'].name}. We confirm the time in both IST and your local time, "
                    "and can choose another start time that suits your family."))
    methods = [label for _, label in site.payment_methods] if site else []
    if methods:
        faq.append((f"How do I pay from {the}{name}?",
                    "You can pay online with " + ", ".join(m.split(" (")[0].split(" –")[0] for m in methods[:-1])
                    + (" or " if len(methods) > 1 else "") + methods[-1].split(" (")[0].split(" –")[0] + ". "
                    + (site.payment_note or "")))
    if site and site.ships_prasadam_to(country):
        faq.append((f"Can you send Prasadam to {the}{name}?",
                    f"Yes. We courier {site.prasadam_items[:1].lower() + site.prasadam_items[1:] if site.prasadam_items else 'dry prasadam'}. "
                    + (f"It usually takes {site.prasadam_days_abroad if name != 'India' else site.prasadam_days_india}. " if (site.prasadam_days_abroad or site.prasadam_days_india) else "")
                    + (site.prasadam_cost or "")))
    elif site and site.prasadam_abroad_text:
        faq.append((f"Can you send Prasadam to {the}{name}?", site.prasadam_abroad_text))
    faq.append(("What if someone in the family cannot join live?",
                "We can send a recording of the ritual after it ends, and the Sankalpam is still recited in their name."))
    return faq


# ---- boxes of the country and city pages: admin → Website Pages → Country & city pages (core/page_parts.py) ----
COUNTRY_CONDITIONS = {"in person": "in_person", "online only": "online_only", "ships prasadam": "ships",
                      "no prasadam shipping": "no_ships", "international cards": "intl_cards",
                      "delivery days": "has_days", "both days": "both_days"}


def country_values(country, site, rows=(), in_person=False, city=None, city_tz=None, main_city=None):
    name = country.name
    ships = bool(site and site.ships_prasadam_to(country))
    methods = [label for _, label in site.payment_methods] if site else []
    short = [m.split(" (")[0].split(" –")[0] for m in methods]
    india, abroad = (site.prasadam_days_india, site.prasadam_days_abroad) if site else ("", "")
    first = rows[0] if rows else None
    items = site.prasadam_items if site else ""
    tz_ok = bool(city_tz and city_tz.get("offset"))
    return {
        "country": name, "the_country": ("the " if name in ("USA", "UAE", "United Kingdom") else "") + name,
        "main_city": main_city.name if main_city else "",
        "first_city": first["city"].name if first else "", "diff_phrase": first["diff_phrase"] if first else "",
        "local_start": first["local_start"] if first else "",
        "payment_methods_short": (", ".join(short[:-1]) + (" or " if len(short) > 1 else "") + short[-1]) if short else "",
        "payment_note": (site.payment_note if site else "") or "",
        "prasadam_items": items, "courier_items": items[:1].lower() + items[1:] if items else "dry prasadam",
        "prasadam_countries": site.prasadam_countries if site else "", "prasadam_cost": site.prasadam_cost if site else "",
        "prasadam_days_india": india, "prasadam_days_abroad": abroad,
        "glance_days": abroad if name != "India" else india, "faq_days": abroad if name != "India" else india,
        "prasadam_abroad_text": site.prasadam_abroad_text if site else "", "email": site.email if site else "",
        "city": city.name if city else "", "city_diff_phrase": city_tz["diff_phrase"] if tz_ok else "",
        "city_local_start": city_tz["local_start"] if tz_ok else "",
        # conditions
        "in_person": in_person, "online_only": not in_person, "ships": ships, "no_ships": not ships,
        "intl_cards": bool(site and site.pay_international_cards), "has_days": bool(india or abroad),
        "both_days": bool(india and abroad),
    }


def country_parts(country, site, **kw):
    from .page_parts import page_parts
    parts = page_parts("country-page", country_values(country, site, **kw), COUNTRY_CONDITIONS)
    for n, it in enumerate(parts.get("cp_glance", {}).get("items", [])):
        it["delay"] = 200 + 80 * n
    return parts
