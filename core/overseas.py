"""Information for customers outside India: time differences, the online steps and the FAQ shown on country and city pages.
Payment methods and Prasadam delivery come from admin → Website Settings (Overseas Customers)."""
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from .wording import W, W_list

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


def _as_lines(rows):
    return "\n".join(" | ".join(r) for r in rows)


def online_steps(request=None):
    """[(icon, title, text)] – admin → Website Pages → Header, footer & shared parts → Words & labels."""
    return [tuple(r) for r in W_list("site-wide", _as_lines(ONLINE_STEPS), cols=3, request=request)]


def sankalpam_details(request=None):
    return [tuple(r) for r in W_list("site-wide", _as_lines(SANKALPAM_DETAILS), cols=2, request=request)]


def _hours(minutes):
    h, m = divmod(abs(minutes), 60)
    half = "½" if m == 30 else (f" h {m} min" if m else "")
    unit = W("site-wide", "hours") if h != 1 or m else W("site-wide", "hour")
    return f"{h}{half} {unit}" if m in (0, 30) else f"{h}{half}"


def time_difference(tz_name, now=None):
    """{"zone", "diff_text", "example"} for a time zone, using today's offsets (so summer time is handled), or None."""
    try:
        zone = ZoneInfo(tz_name)
    except Exception:
        return None
    now = now or datetime.now(IST)
    offset = int((now.astimezone(zone).utcoffset() - now.utcoffset()).total_seconds() // 60)
    if offset == 0:
        diff = W("site-wide", "Same time as India")
    elif offset < 0:
        diff = W("site-wide", "{hours} behind India", hours=_hours(offset))
    else:
        diff = W("site-wide", "{hours} ahead of India", hours=_hours(offset))
    start = datetime.combine(now.date(), RITUAL_START, IST)
    local = start.astimezone(zone)
    day = {-1: W("site-wide", ", the evening before"), 1: W("site-wide", ", the next day")}.get((local.date() - start.date()).days, "")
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


def country_faq(country, site, rows, request=None):
    """[(question, answer)] for a country page – built from real settings, so it changes when admin changes.
    Wording: admin → Website Pages → Country page → Words & labels."""
    name = country.name
    the = "the " if name in ("USA", "UAE", "United Kingdom") else ""
    w = lambda text, **v: W("country-page", text, request, the=the, country=name, **v)
    faq = [(w("Can I book a Homam or Pooja from {the}{country}?"),
            w("Yes. Our Shastrigal perform the ritual in Chennai, India, and you join live on Zoom or Google Meet from {the}{country}. "
              "The Sankalpam is recited in your family's names, gotram and nakshatram, exactly as if you were there."))]
    if rows:
        first = rows[0]
        v = {"city": first["city"].name, "time_difference": first["diff_phrase"], "local_start": first["local_start"]}
        faq.append((w("What time will the Homam be in {the}{country}?"),
                    w("{city} is {time_difference}. A Homam starting at 7:00 AM in Chennai is {local_start} in {city}. "
                      "We confirm the time in both IST and your local time, and can choose another start time that suits your family.", **v)))
    methods = [label for _, label in site.payment_methods] if site else []
    if methods:
        short = [m.split(" (")[0].split(" –")[0] for m in methods]
        joined = ", ".join(short[:-1]) + (w(" or ") if len(short) > 1 else "") + short[-1]
        faq.append((w("How do I pay from {the}{country}?"),
                    w("You can pay online with {payment_methods}. ", payment_methods=joined) + (site.payment_note or "")))
    if site and site.ships_prasadam_to(country):
        items = site.prasadam_items[:1].lower() + site.prasadam_items[1:] if site.prasadam_items else w("dry prasadam")
        days = (site.prasadam_days_abroad if name != "India" else site.prasadam_days_india)
        faq.append((w("Can you send Prasadam to {the}{country}?"),
                    w("Yes. We courier {prasadam_items}. ", prasadam_items=items)
                    + (w("It usually takes {days}. ", days=days) if (site.prasadam_days_abroad or site.prasadam_days_india) else "")
                    + (site.prasadam_cost or "")))
    elif site and site.prasadam_abroad_text:
        faq.append((w("Can you send Prasadam to {the}{country}?"), site.prasadam_abroad_text))
    faq.append((w("What if someone in the family cannot join live?"),
                w("We can send a recording of the ritual after it ends, and the Sankalpam is still recited in their name.")))
    return faq
