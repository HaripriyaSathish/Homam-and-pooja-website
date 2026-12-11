"""Locations page SEO content (digital marketing document, December 2026) – every block is a Page Section, so all
of it is edited in admin → Website Pages → Locations (sections) and admin → Locations (regions, cities).

Kept in line with the client's review rules:
  * in person is claimed for Chennai only (City.in_person_available) – the FAQ and closing banner say so;
  * no “50+ priests” / Home counter figures – the counters are counted from the location data ({regions} …);
  * astrology card speaks of parihara rituals, not consultations;
  * no standard booking lead time and no festival dates – the “Plan Ahead” cards come from the Events menu.
Only empty / old default text is replaced and a section is only added when the page has none of that design,
so anything already edited in admin is kept. Running it twice changes nothing.
"""
from django.db import migrations

META_TITLE = "Homam & Pooja Services Worldwide | Our Locations | Shastrigal"
META_DESC = ("Find Homam and Pooja services worldwide with experienced Vedic priests at Shastrigal. Explore our service "
             "locations across the USA, UK, Canada, Australia and more.")
SUBTITLE = ("From New Jersey to Chennai, London to Sydney, Dubai to Singapore, experienced Shastrigals perform sacred homams "
            "and poojas for families in 30+ locations across 8 regions. Find your city and plan your ritual with us.")

# country name: (intro, longitude, latitude)
REGIONS = {
    "USA": ("Shastrigal arranges Homam and Pooja services for Hindu families across the USA, including Arizona, California, "
            "Florida, New York and other listed locations.", -96, 39),
    "India": ("Families in Chennai, Coimbatore, Bengaluru and Hyderabad can explore traditional Homam and Pooja services "
              "through Shastrigal.", 80.3, 13.1),
    "United Kingdom": ("Tamil Hindu families in London, Manchester and Birmingham can arrange traditional Homam and Pooja "
                       "rituals with Shastrigal.", -2, 53.5),
    "Canada": ("Families in Toronto and Vancouver can plan sacred Homam and Pooja services around their local schedules.",
               -98, 56),
    "Australia": ("Devotees in Sydney, Melbourne and Perth can arrange Vedic Homam and Pooja services with timings planned "
                  "around Australian time.", 134, -26),
    "Singapore & Malaysia": ("Tamil Hindu families in Singapore and Kuala Lumpur can arrange traditional Pooja and Homam "
                             "services with Shastrigal.", 103.8, 1.4),
    "UAE & Gulf": ("Devotees in Dubai, Abu Dhabi and Doha can explore Homam and Pooja services and coordinate their ritual "
                   "timings with our team.", 54.4, 24.5),
    "Europe & more": ("Shastrigal welcomes enquiries from devotees in Germany, France, the Netherlands, Ireland and "
                      "Switzerland for traditional Vedic rituals.", 9, 48),
}

TIME_ZONES = {
    "Arizona": "America/Phoenix", "California": "America/Los_Angeles", "Los Angeles": "America/Los_Angeles",
    "Chicago": "America/Chicago", "Florida": "America/New_York", "Miami": "America/New_York",
    "Michigan": "America/Detroit", "New Jersey": "America/New_York", "New York": "America/New_York",
    "Chennai": "Asia/Kolkata", "Coimbatore": "Asia/Kolkata", "Bengaluru": "Asia/Kolkata", "Hyderabad": "Asia/Kolkata",
    "London": "Europe/London", "Manchester": "Europe/London", "Birmingham": "Europe/London",
    "Toronto": "America/Toronto", "Vancouver": "America/Vancouver",
    "Sydney": "Australia/Sydney", "Melbourne": "Australia/Melbourne", "Perth": "Australia/Perth",
    "Singapore": "Asia/Singapore", "Kuala Lumpur": "Asia/Kuala_Lumpur",
    "Dubai": "Asia/Dubai", "Abu Dhabi": "Asia/Dubai", "Doha": "Asia/Qatar",
    "Germany": "Europe/Berlin", "France": "Europe/Paris", "Netherlands": "Europe/Amsterdam",
    "Ireland": "Europe/Dublin", "Switzerland": "Europe/Zurich",
}

SERVICES = [
    ("homam", "Homam", "Traditional Vedic fire rituals performed by experienced priests for prayers, peace and prosperity."),
    ("special-homam", "Special Homam", "Specialised Homam rituals for important occasions, spiritual prayers and family "
                                       "well-being."),
    ("monthly-homam", "Monthly Homam", "Arrange monthly Homam rituals to continue your family's prayers and spiritual "
                                       "observances throughout the year."),
    ("poojas", "Poojas", "Traditional Hindu Pooja services for deities, festivals and important family occasions."),
    ("ceremonies", "Ceremonies", "Traditional Hindu ceremonies conducted with Vedic procedures and guidance from "
                                 "experienced priests."),
    ("pariharam", "Pariharam", "Parihara Poojas and remedial rituals performed according to traditional Vedic practices."),
    ("japam", "Japam", "Sacred mantra chanting and Vedic Japam rituals performed with devotion and traditional practices."),
    ("kumbabhishekam", "Kumbabhishekam", "Traditional temple consecration ceremonies conducted according to Vedic customs "
                                         "and rituals."),
    ("astrology-solutions", "Astrology Solutions", "Vedic parihara Homams and Poojas chosen according to traditional "
                                                   "astrological remedies."),
]

TZ_ROWS = [
    ("Chennai, Coimbatore, Bengaluru, Hyderabad", "Same time", "Same time"),
    ("New York, New Jersey, Miami, Florida, Michigan, Toronto", "10½ hours behind", "9½ hours behind"),
    ("Chicago", "11½ hours behind", "10½ hours behind"),
    ("Arizona", "12½ hours behind", "12½ hours behind (no clock change)"),
    ("Los Angeles, California, Vancouver", "13½ hours behind", "12½ hours behind"),
    ("London, Manchester, Birmingham, Ireland", "5½ hours behind", "4½ hours behind"),
    ("Germany, France, Netherlands, Switzerland", "4½ hours behind", "3½ hours behind"),
    ("Dubai, Abu Dhabi", "1½ hours behind", "1½ hours behind"),
    ("Doha", "2½ hours behind", "2½ hours behind"),
    ("Singapore, Kuala Lumpur", "2½ hours ahead", "2½ hours ahead"),
    ("Perth", "2½ hours ahead", "2½ hours ahead (no clock change)"),
    ("Sydney, Melbourne", "4½ hours ahead", "5½ hours ahead"),
]

FAQ = [
    ("Which locations do you serve?",
     "Shastrigal serves devotees across eight regions, including the USA, India, UK, Canada, Australia, Singapore and "
     "Malaysia, UAE and Gulf, and Europe. Explore the location list above for the cities covered."),
    ("My city is not listed. Can I still book?",
     "Yes. Contact our team with your city and country. We will check the available Homam and Pooja service options for "
     "your location."),
    ("Do you perform rituals in person?",
     "In-person rituals are available in Chennai. For every other location, our priests perform the ritual in India and "
     "your family joins it live online. Each location card shows which applies."),
    ("How early should I book?",
     "We suggest booking as early as you can, especially for festival days, so our team can fix a suitable muhurtham and "
     "confirm the time in your local time zone."),
    ("Can you perform a ritual for a temple or community event?",
     "Yes. We perform Kumbabhishekam and other temple ceremonies. Write to us with the location and details of the event "
     "and our team will guide you."),
]

# layout: (order, admin label, section fields, items as dicts)
SECTIONS = [
    ("loc_finder", 1, "Locations – City finder", {
        "heading": "Find your city or country", "sub_heading": "Type a city, state or country",
        "button_text": "Find My City", "button_link": "#where-we-serve",
    }, [{"title": t} for t in ("New Jersey", "London", "Chennai", "Sydney", "Dubai", "Singapore")]),
    ("loc_network", 2, "Locations – One Team, Every Time Zone", {
        "tag_line": "WORLDWIDE", "heading": "One Team,", "highlight": "Every Time Zone",
        "description": "Shastrigal provides Homam and Pooja services for devotees across multiple countries. Our experienced "
                       "Vedic priests help families stay connected with their traditions through carefully planned rituals, "
                       "whether they join online or attend in person where available. Explore the regions we serve.",
        "image_alt": "World map with gold pins marking the regions where Shastrigal performs Homam and Pooja services",
    }, [
        {"title": "Regions Served", "value": "{regions}", "icon": "public"},
        {"title": "Locations Worldwide", "value": "{locations}", "icon": "location_on"},
        {"title": "Sacred Service Types", "value": "{services}", "icon": "local_fire_department"},
        {"title": "Time in India Now", "value": "{ist}", "icon": "schedule"},
    ]),
    ("loc_regions", 3, "Locations – Where We Serve", {
        "tag_line": "OUR LOCATIONS", "heading": "Where", "highlight": "We Serve",
        "description": "Explore our Homam and Pooja service locations across eight regions. Select your country or region to "
                       "find the cities we serve. If your location is not listed, contact our team to check availability.",
        "button_text": "Ask Our Team", "button_link": "/contact/",
    }, []),
    ("loc_services", 4, "Locations – Sacred Services in Every City", {
        "tag_line": "OUR RITUALS", "heading": "Sacred Services", "highlight": "in Every City",
        "description": "Explore Shastrigal's range of traditional Homam, Pooja and Vedic ritual services. Choose the ritual "
                       "that suits your family's spiritual needs and occasion.",
    }, None),   # items built from the service categories
    ("loc_timezones", 5, "Locations – Plan Around Your Time Zone", {
        "tag_line": "TIME ZONES", "heading": "Plan Around", "highlight": "Your Time Zone",
        "description": "Planning an online Homam or Pooja from another country? Ritual timings are coordinated using India "
                       "Standard Time (IST) and confirmed in your local time zone. Check the time difference for your city "
                       "and date so you can join your family's ritual at the right time.",
        "sub_heading": "Time differences may change during daylight saving time in certain countries. Share your city and "
                       "ritual date with our team to confirm the exact local time.",
        "extra_text": "07:00",
    }, [{"title": a, "description": b, "value": c} for a, b, c in TZ_ROWS]),
    ("loc_steps", 6, "Locations – How Booking Works", {
        "tag_line": "SIMPLE STEPS", "heading": "How Booking Works", "highlight": "in Your City",
        "button_text": "Start Planning", "button_link": "/contact/",
    }, [
        {"title": "Choose Your City and Ritual", "icon": "location_city",
         "description": "Select your location and choose the Homam or Pooja that suits your family's requirements."},
        {"title": "Share Your Details", "icon": "edit_note",
         "description": "Provide the names, gotra and nakshatra required for the sankalpam and ritual arrangements."},
        {"title": "Confirm the Time", "icon": "alarm_on",
         "description": "Our team coordinates the muhurtham and confirms the ritual time in your local time zone."},
        {"title": "Take Part", "icon": "volunteer_activism",
         "description": "Attend the ritual in person where available or join the live online ritual from your location."},
    ]),
    ("loc_events", 7, "Locations – Plan Ahead for Auspicious Days", {
        "tag_line": "AUSPICIOUS DAYS", "heading": "Plan Ahead for", "highlight": "Auspicious Days",
        "description": "Mark important Hindu festivals and auspicious occasions on your calendar. Explore upcoming festival "
                       "Poojas and Homam rituals, and plan your family's prayers in advance, wherever you live.",
        "button_text": "Book This Ritual", "item_limit": 4,
    }, []),
    ("loc_contact", 8, "Locations – Talk to Our Team", {
        "tag_line": "WE'RE HERE TO HELP", "heading": "Talk to", "highlight": "Our Team",
        "description": "Looking for Homam or Pooja services in your city? Our team can help you explore available rituals, "
                       "understand the booking process and confirm service availability in your location. Call or message "
                       "us for guidance.",
        "extra_text": "Home base",
    }, []),
    ("faq", 9, "Locations – FAQ", {"tag_line": "FAQ", "heading": "Frequently Asked Questions"},
     [{"title": q, "description": a} for q, a in FAQ]),
]

OLD_CTA_TEXT = "We perform online Homam and Pooja for devotees in every country. Talk to us."
CTA_HEADING = "Don't See Your City? Tell Us Where You Are"
CTA_TEXT = ("Our devotees come from every continent. Share your city and our team will confirm how we can serve your "
            "family, in person in Chennai or live online.")


def forwards(apps, schema_editor):
    Page = apps.get_model("core", "Page")
    Section = apps.get_model("core", "Section")
    SectionItem = apps.get_model("core", "SectionItem")
    Country = apps.get_model("core", "Country")
    City = apps.get_model("core", "City")
    ServiceCategory = apps.get_model("services", "ServiceCategory")

    for country in Country.objects.all():
        if country.name in REGIONS:
            intro, lon, lat = REGIONS[country.name]
            if not country.intro:
                country.intro = intro
            if country.map_longitude is None and country.map_latitude is None:
                country.map_longitude, country.map_latitude = lon, lat
            country.save()
    for city in City.objects.filter(time_zone=""):
        if city.name in TIME_ZONES:
            city.time_zone = TIME_ZONES[city.name]
            city.save(update_fields=["time_zone"])

    page = Page.objects.filter(slug="locations").first()
    if not page:
        return
    if not page.meta_title:
        page.meta_title = META_TITLE
    if not page.meta_description:
        page.meta_description = META_DESC
    if not page.banner_tag:
        page.banner_tag = "OUR LOCATIONS"
    if page.banner_title in ("", "Our Locations", "Locations"):
        page.banner_title = "Our Locations:"
        if not page.banner_highlight:
            page.banner_highlight = "Vedic Homam & Pooja Services Wherever You Are"
    if page.banner_subtitle in ("", "Vedic Homam and Pooja services for devotees across the world"):
        page.banner_subtitle = SUBTITLE
    if not page.banner_image_alt:
        page.banner_image_alt = "Golden globe resting on brass lamps and lotus flowers with a temple tower in the background"
    page.save()

    for layout, order, label, fields, items in SECTIONS:
        if Section.objects.filter(page=page, layout=layout).exists():
            continue
        section = Section.objects.create(page=page, layout=layout, admin_label=label, order=order, is_active=True, **fields)
        if items is None:   # service cards from the visible categories
            cats = {c.slug: c for c in ServiceCategory.objects.filter(is_active=True)}
            items = [{"title": name, "description": text, "icon": cats[slug].icon or "local_fire_department",
                      "link": f"/services/?category={slug}", "image": cats[slug].image.name if cats[slug].image else ""}
                     for slug, name, text in SERVICES if slug in cats]
        for i, item in enumerate(items, 1):
            SectionItem.objects.create(section=section, order=i, is_active=True, **item)

    cta = Section.objects.filter(page=page, layout="simple_cta").first()
    if cta:
        if cta.heading in ("", "Don't see your city?"):
            cta.heading = CTA_HEADING
        if cta.description in ("", OLD_CTA_TEXT):
            cta.description = CTA_TEXT
        cta.order = 10
        cta.save()


def backwards(apps, schema_editor):
    Section = apps.get_model("core", "Section")
    labels = [label for _, _, label, _, _ in SECTIONS]
    Section.objects.filter(page__slug="locations", admin_label__in=labels).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0030_locations_sections"), ("services", "0038_service_card_crop")]
    operations = [migrations.RunPython(forwards, backwards)]
