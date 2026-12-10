"""Client review before launch (December 2026).

1. Home counters (Homams / Rituals / Devotees / Online Poojas) hidden until the client confirms the figures
   (admin → Page Sections → “Home – Counters”: enter the numbers and tick “Visible”).
2. One official e-mail everywhere (shastrigal.poojaservice@gmail.com) and one correctly spelt address
   (“Dhenupuri Housing Colony”, as on the client's own site).
4. About Us: the unconfirmed “50+ members across the world” and “all four Vedas” claims removed.
5. Astrology: worded as Vedic parihara Homams & Poojas – not a horoscope / astrology consultation centre;
   the Astrology Solutions category gets its own page that explains this.
6. City pages: their own text (time difference to India, how online participation works) and in-person
   services only where we really operate (Chennai); every other city lists online services only.
Texts are changed only where the old wording is still there, so later admin edits are kept.
"""
from django.db import migrations

OLD_EMAIL = "sesha.sathya@gmail.com"
EMAIL = "shastrigal.poojaservice@gmail.com"
STREET = "Shivalaya No 82 A, Dhenupuri Housing Colony, Anjaneyar Kovil Street, Madambakkam, Chennai 600126, Tamil Nadu, India"
SITE_ADDRESS = "Homam & Pooja Services, " + STREET

TEXT_FIXES = [
    # about
    ("We have a team of 50+ members across the world who perform Pooja and Homam. ", ""),
    ("Our services follow the traditions of all four Vedas: Rig, Yajur, Sama and Atharva Veda.",
     "Every Homam, Pooja and Japam is performed with the traditional Vedic mantras and procedures, in person in Chennai "
     "and online for devotees around the world."),
    # home – astrology wording
    ("Our Vedic astrologers understand the significance of these rituals in dispelling negativity and inviting positivity "
     "into your life.",
     "Pariharam Homams and Poojas are traditional Vedic remedies, performed by our priests with your Sankalpam to help "
     "dispel negativity and invite positivity into your life."),
    ("Vedic remedy poojas performed based on astrologers' guidance to seek divine blessings.",
     "Vedic parihara (remedy) Homams and Poojas for doshas in your horoscope, performed by our priests with your Sankalpam."),
    # policies – no horoscope reading / consultation service
    ("- Providing requested horoscope readings and astrological remedy consultations.",
     "- Performing the parihara (remedy) Homams, Poojas and Japams you request."),
    ("Vedic Pandit booking, astrological remedy consultations and worldwide Prasadam delivery",
     "Vedic Pandit booking, astrological parihara (remedy) Homams and Poojas, and worldwide Prasadam delivery"),
    ("- Astrological readings and remedy guidance are advisory and do not replace professional medical, legal or financial advice.",
     "- Information on our website about doshas and parihara rituals is general and faith-based. We do not provide horoscope "
     "readings, and our rituals do not replace professional medical, legal or financial advice."),
    # address spelling / one format
    ("Dhanapuri Housing Colony", "Dhenupuri Housing Colony"),
    ("Madambakkam, Chennai 600126, India", "Madambakkam, Chennai 600126, Tamil Nadu, India"),
    (OLD_EMAIL, EMAIL),
]

CATEGORY_TEXT = {
    "pariharam": ("Vedic remedies based on astrological guidance.",
                  "Vedic parihara (remedy) Homams and Poojas for doshas and difficult planetary periods."),
    "astrology-solutions": ("Horoscope consultation and muhurtham guidance.",
                            "Vedic parihara Homams and Poojas for doshas seen in your horoscope – performed by our "
                            "Shastrigal, online or in person. We are not a horoscope consultation centre."),
}

# ---------------------------------------------------------------- Astrology Solutions page
ASTRO_INTRO = (
    "Many devotees come to us after an astrologer has pointed out a dosha or a difficult planetary period in their "
    "horoscope – Navagraha dosha, Rahu–Ketu or Sarpa dosha, Kuja (Chevvai) dosha, Shani's influence, or long-standing "
    "obstacles in marriage, career or health. In the Vedic tradition the remedy (parihara) is a Homam, Pooja or Japam "
    "performed with the right mantras and a Sankalpam in your name.\n\n"
    "That is what we do at Shastrigal: our experienced Vedic priests perform **parihara Homams and Poojas** for these "
    "doshas – in person in Chennai, or **online for devotees worldwide**, streamed live so your family can take part "
    "from home.\n\n"
    "Please note: we are not a horoscope reading or astrology consultation centre. If your astrologer has suggested a "
    "remedy, share it with us and we will arrange the right Homam or Pooja."
)
ASTRO_FAQ = [
    ("Do you provide horoscope reading or astrology consultation?",
     "No. Shastrigal is a Vedic Homam and Pooja service. We perform the parihara (remedy) Homams, Poojas and Japams that "
     "are traditionally prescribed for doshas. If your astrologer has suggested a remedy, share it with us and we will "
     "arrange it."),
    ("Which Homam is done for which dosha?",
     "Traditionally, Navagraha Homam or the individual planet's Shanthi Homam is done for planetary doshas, Sarpa "
     "Shanthi or Kala Sarpa Dosha Homam for Sarpa / Naga dosha, Kuja Dosha Nivarana Homam for Chevvai dosha and Shani "
     "Shanthi Homam for Shani's influence. Follow the remedy your astrologer suggests; we can explain each ritual."),
    ("Can I take part from outside India?",
     "Yes. The Homam is performed by our Shastrigal in India and streamed live. The Sankalpam is recited in your names, "
     "gotram and nakshatram, so you can take part from anywhere in the world."),
    ("How do I book a parihara Homam?",
     "Open the Homam below and press Book Now, or message us on WhatsApp with the remedy suggested by your astrologer "
     "and your preferred date."),
]

# ---------------------------------------------------------------- City pages
HOW = ("How to book: choose a Homam or Pooja below, select the number of Pandits and pay securely online – prices can "
       "be viewed in ₹, $, £ or S$ – or message us on WhatsApp. We confirm the date and time in IST and in your local "
       "time, and send the live video link before the ritual begins.")
LIVE = ("Every ritual is performed by our Shastrigal in India and streamed live, so you and your family can join from "
        "{name} and take part in the Sankalpam, which is recited in your names, gotram and nakshatram.")
US_ET = ("{name} is 10½ hours behind India (9½ hours during US daylight saving), so a Homam that starts at 7:00 AM IST "
         "is at 8:30 PM the previous evening in {name} (9:30 PM in summer) – easy to join after work.")
US_CT = ("{name} is 11½ hours behind India (10½ hours during US daylight saving), so a Homam that starts at 7:00 AM IST "
         "is at 7:30 PM the previous evening in {name} (8:30 PM in summer).")
US_PT = ("{name} is 13½ hours behind India (12½ hours during US daylight saving), so a Homam that starts at 7:00 AM IST "
         "is at 5:30 PM the previous afternoon in {name} (6:30 PM in summer).")
UK = ("{name} is 5½ hours behind India (4½ hours during British Summer Time), so a ritual at 12:30 PM IST is at "
      "7:00 AM in {name} (8:00 AM in summer) – before the working day starts.")
EU = ("{name} is 4½ hours behind India (3½ hours in summer), so a ritual at 12:30 PM IST is at 8:00 AM in {name} "
      "(9:00 AM in summer).")
AU_E = ("{name} is 4½ hours ahead of India (5½ hours during daylight saving), so a Homam at 7:00 AM IST is at "
        "11:30 AM in {name} (12:30 PM in summer).")
SG = ("{name} is 2½ hours ahead of India, so a Homam that starts at 7:00 AM IST is at 9:30 AM in {name}.")
GULF4 = ("{name} is 1½ hours behind India, so a Homam at 9:00 AM IST is at 7:30 AM in {name}.")
GULF3 = ("{name} is 2½ hours behind India, so a Homam at 9:00 AM IST is at 6:30 AM in {name}.")
INDIA = ("{name} is on Indian Standard Time, so you join at exactly the time the ritual is performed. For in-person "
         "rituals outside Chennai, please contact us to check availability.")

CITIES = {
    "arizona-usa": ("Families in Phoenix, Tucson and across Arizona can book Vedic Homam and Pooja online and watch "
                    "them live from home.",
                    "Arizona does not change its clocks: it is 12½ hours behind India all year, so a Homam that starts "
                    "at 7:00 AM IST is at 6:30 PM the previous evening in Arizona."),
    "california-usa": ("From the Bay Area to San Diego, devotees in California can book Homam, Pooja and Japam online "
                       "and take part live.", US_PT),
    "chicago-usa": ("Devotees in Chicago and the suburbs of Illinois can book Vedic Homam and Pooja online and join the "
                    "ritual live from home.", US_CT),
    "florida-usa": ("Devotees across Florida – Orlando, Tampa, Jacksonville and beyond – can book Homam and Pooja online "
                    "and watch them live.", US_ET),
    "los-angeles-usa": ("Devotees in Los Angeles and Southern California can book Vedic rituals online for birthdays, "
                        "new beginnings or dosha parihara, and join live.", US_PT),
    "miami-usa": ("Devotees in Miami and South Florida can book Homam and Pooja online and take part in the Sankalpam "
                  "live from home.", US_ET),
    "michigan-usa": ("Devotees in Detroit, Troy, Novi, Ann Arbor and across Michigan can book Vedic Homam and Pooja online "
                     "and join live.", US_ET),
    "new-jersey-usa": ("Devotees in Edison, Jersey City and across New Jersey can book Homam, Pooja and Japam online and "
                       "watch them live.", US_ET),
    "new-york-usa": ("Devotees in New York City, Long Island and upstate New York can book Vedic rituals online and join "
                     "them live from home.", US_ET),
    "chennai-india": ("Homam and Pooja in Chennai – performed in person by our Shastrigal at your home, office or temple, "
                      "or online live for family members elsewhere.",
                      "Our office is in Madambakkam, Chennai. For in-person rituals, tell us your date, venue and the "
                      "number of Pandits, and we will confirm the arrangements and Pooja items. Relatives in other cities "
                      "or countries can join the same ritual online through the live video link."),
    "coimbatore-india": ("Devotees in Coimbatore can book Vedic Homam and Pooja online with our Shastrigal and take part "
                         "live.", INDIA),
    "bengaluru-india": ("Devotees in Bengaluru can book Homam, Pooja and Japam online and take part live – no travel and "
                        "no arranging of Pooja items needed.", INDIA),
    "hyderabad-india": ("Devotees in Hyderabad can book Vedic Homam and Pooja online with our Shastrigal and join the "
                        "ritual live.", INDIA),
    "london-united-kingdom": ("Devotees in London can book Vedic Homam and Pooja online and take part live from home.", UK),
    "manchester-united-kingdom": ("Devotees in Manchester and the North West can book Homam and Pooja online and join "
                                  "them live.", UK),
    "birmingham-united-kingdom": ("Devotees in Birmingham and the Midlands can book Vedic rituals online and take part "
                                  "live from home.", UK),
    "toronto-canada": ("Devotees in Toronto, Brampton, Mississauga and Scarborough can book Homam and Pooja online and "
                       "join them live.", US_ET),
    "vancouver-canada": ("Devotees in Vancouver, Surrey and across British Columbia can book Vedic Homam and Pooja online "
                         "and take part live.", US_PT),
    "sydney-australia": ("Devotees in Sydney can book Vedic Homam and Pooja online and watch them live in the late "
                         "morning, Sydney time.", AU_E),
    "melbourne-australia": ("Devotees in Melbourne can book Homam, Pooja and Japam online and take part live from home.",
                            AU_E),
    "perth-australia": ("Devotees in Perth can book Vedic Homam and Pooja online and join them live.",
                        "Perth is 2½ hours ahead of India, so a Homam that starts at 7:00 AM IST is at 9:30 AM in Perth."),
    "singapore-singapore": ("Devotees in Singapore can book Vedic Homam and Pooja online and take part live in the "
                            "morning, Singapore time.", SG),
    "kuala-lumpur-singapore-asia": ("Devotees in Kuala Lumpur and across Malaysia can book Homam and Pooja online and "
                                    "join them live.", SG),
    "dubai-uae": ("Devotees in Dubai can book Vedic Homam and Pooja online and take part live before the working day.",
                  GULF4),
    "abu-dhabi-uae-gulf": ("Devotees in Abu Dhabi can book Homam, Pooja and Japam online and join them live from home.",
                           GULF4),
    "doha-uae-gulf": ("Devotees in Doha and across Qatar can book Vedic Homam and Pooja online and take part live.", GULF3),
    "germany-europe-more": ("Devotees in Germany – Berlin, Frankfurt, Munich and beyond – can book Vedic Homam and Pooja "
                            "online and join live.", EU),
    "france-europe-more": ("Devotees in Paris and across France can book Homam and Pooja online and take part live from "
                           "home.", EU),
    "netherlands-europe-more": ("Devotees in Amsterdam, Eindhoven and across the Netherlands can book Vedic rituals "
                                "online and join them live.", EU),
    "ireland-europe-more": ("Devotees in Dublin and across Ireland can book Vedic Homam and Pooja online and take part live.",
                            UK),
    "switzerland-europe-more": ("Devotees in Zurich, Geneva and across Switzerland can book Homam and Pooja online and "
                                "join them live.", EU),
}
IN_PERSON = ["chennai-india"]


def _fix(text):
    for old, new in TEXT_FIXES:
        text = text.replace(old, new)
    return text


def _short_name(city):
    return city.name.split(",")[0].strip()


def forwards(apps, schema_editor):
    SiteSettings = apps.get_model("core", "SiteSettings")
    Page = apps.get_model("core", "Page")
    Section = apps.get_model("core", "Section")
    SectionItem = apps.get_model("core", "SectionItem")
    PolicyPage = apps.get_model("core", "PolicyPage")
    City = apps.get_model("core", "City")
    ServiceCategory = apps.get_model("services", "ServiceCategory")

    # 1. counters hidden until the client confirms the figures
    Section.objects.filter(page__slug="home", layout="stats").update(is_active=False)

    # 2. one e-mail, one address
    for site in SiteSettings.objects.all():
        changed = []
        if site.email != EMAIL:
            site.email = EMAIL
            changed.append("email")
        if "Shivalaya" in (site.address or "") or not site.address:
            if site.address != SITE_ADDRESS:
                site.address = SITE_ADDRESS
                changed.append("address")
        if changed:
            site.save(update_fields=changed)

    # 2 / 4 / 5. text fixes wherever the old wording is still there
    for model, fields in ((Section, ["heading", "sub_heading", "description"]), (SectionItem, ["title", "description"]),
                          (PolicyPage, ["intro", "content"]), (Page, ["banner_subtitle", "meta_description"]),
                          (City, ["intro", "content"])):
        for obj in model.objects.all():
            changed = [f for f in fields if _fix(getattr(obj, f) or "") != (getattr(obj, f) or "")]
            for f in changed:
                setattr(obj, f, _fix(getattr(obj, f)))
            if changed:
                obj.save(update_fields=changed)

    # 5. categories + Astrology Solutions page
    for slug, (old, new) in CATEGORY_TEXT.items():
        ServiceCategory.objects.filter(slug=slug, description=old).update(description=new)
    astro = ServiceCategory.objects.filter(slug="astrology-solutions").first()
    if astro and not Page.objects.filter(slug="astrology-solutions").exists():
        page = Page.objects.create(
            slug="astrology-solutions", title="Astrology Solutions", menu_title="Astrology Solutions",
            show_in_menu=False, show_in_footer=False, menu_order=90,
            meta_title="Astrology Remedies – Vedic Parihara Homams & Poojas Online | Shastrigal",
            meta_description="Vedic parihara Homams and Poojas for Navagraha, Rahu–Ketu, Sarpa, Kuja and Shani doshas – "
                             "performed by Shastrigal in Chennai and streamed live worldwide. Not a horoscope consultation service.",
            meta_keywords="astrology remedies, dosha parihara, navagraha homam, rahu ketu pariharam, sarpa dosha homam, "
                          "kuja dosha homam, shani shanthi homam, online parihara pooja, astrology solutions")
        wa = SiteSettings.objects.first()
        wa_link = f"https://wa.me/{wa.whatsapp_number}" if wa and wa.whatsapp_number else "/contact/"
        Section.objects.create(page=page, order=1, layout="page_intro", heading="Astrology Solutions",
                               highlight="Vedic Parihara Homams & Poojas", description=ASTRO_INTRO,
                               image=astro.image.name if astro.image else "", image_position="right",
                               button_text="Ask on WhatsApp", button_link=wa_link, admin_label="Astrology – Intro")
        for order, (slug, heading, sub) in enumerate([
                ("astrology-solutions", "Parihara Homams", "Homams traditionally performed as remedies for doshas and obstacles."),
                ("navagraha-homams", "Navagraha Shanthi Homams", "A Shanthi Homam for each of the nine planets."),
                ("dosha-nivarana-homams", "Dosha Nivarana Homams", "Sarpa, Kala Sarpa, Kuja, Nakshatra and other dosha parihara Homams.")], 2):
            cat = ServiceCategory.objects.filter(slug=slug).first()
            if cat:
                Section.objects.create(page=page, order=order, layout="featured_services", heading=heading, sub_heading=sub,
                                       service_category=cat, admin_label=f"Astrology – {heading}")
        faq = Section.objects.create(page=page, order=10, layout="faq", heading="Frequently Asked Questions",
                                     admin_label="Astrology – FAQ")
        for i, (q, a) in enumerate(ASTRO_FAQ, 1):
            SectionItem.objects.create(section=faq, order=i, title=q, description=a)

    # 6. city pages
    for city in City.objects.select_related("country"):
        name = _short_name(city)
        changed = []
        if city.slug in CITIES:
            intro, tz = CITIES[city.slug]
            old_boilerplate = not city.content.strip() or "Prasadam can be couriered" in city.content
            if old_boilerplate:
                city.intro = intro
                parts = [tz.format(name=name), HOW] if city.slug in IN_PERSON else \
                    [LIVE.format(name=name), tz.format(name=name), HOW]
                city.content = "\n\n".join(parts)
                changed += ["intro", "content"]
        in_person = city.slug in IN_PERSON
        if city.in_person_available != in_person:
            city.in_person_available = in_person
            changed.append("in_person_available")
        if changed:
            city.save(update_fields=changed)


class Migration(migrations.Migration):
    dependencies = [("core", "0025_client_review_fields"), ("services", "0036_confirmed_prices")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
