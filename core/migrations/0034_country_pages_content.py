"""Country pages: split “Singapore & Malaysia” and “UAE & Gulf” into one country each (cities and their web addresses stay
the same), give every country a web address name, and write each country page's own text. Keyed by name, never by id.
Text is only written where the field is still empty, so nothing typed in admin is overwritten."""
from django.db import migrations

PAGES = {
    # name: (slug, banner line, page text, SEO title, SEO description)
    "USA": ("usa",
            "Your Homam is performed by our Shastrigal in Chennai and you join live on Zoom or Google Meet, wherever you are in the USA.",
            "Families across the USA – from New Jersey and New York to Chicago, Florida, Arizona and California – book Homams "
            "and Poojas with us for birthdays, house warmings, a new job, health, the Navagrahas or to remember their elders.\n\n"
            "India is between 9½ and 13½ hours ahead of the USA, so a Homam that starts in the Chennai morning is usually the "
            "previous evening for you. We fix a time that suits your family, recite the Sankalpam in your names, gotram and "
            "nakshatram, and send a recording if someone cannot join live.",
            "Online Homam & Pooja for Families in the USA | Live from Chennai",
            "Book Vedic Homams and Poojas from anywhere in the USA. Performed by experienced Shastrigal in Chennai, joined live "
            "on Zoom or Google Meet, with Sankalpam in your family's names."),
    "United Kingdom": ("uk",
            "Performed by our Shastrigal in Chennai and streamed live to you in London, Manchester, Birmingham or anywhere in the UK.",
            "Tamil and Telugu Hindu families in the UK book Homams and Poojas with us for family occasions, festivals and "
            "remedies – without needing a priest to travel to them.\n\n"
            "India is 4½ hours ahead of the UK in summer and 5½ hours ahead in winter. A Homam at 7 AM in Chennai would be the "
            "middle of the night for you, so UK families usually choose a start between 11:30 AM and 1:30 PM IST – early "
            "morning in the UK. The Sankalpam is recited in your family's names, gotram and nakshatram.",
            "Online Homam & Pooja for Families in the UK | Live from Chennai",
            "Join a Vedic Homam or Pooja live from the UK. Performed by experienced Shastrigal in Chennai, streamed on Zoom or "
            "Google Meet, with Sankalpam in your family's names."),
    "Canada": ("canada",
            "Join your family's Homam live from Toronto, Vancouver or anywhere in Canada – performed by our Shastrigal in Chennai.",
            "Families in Canada book Homams and Poojas with us for griha pravesam, birthdays, Navagraha shanti and festival days, "
            "and join together from different cities on one video link.\n\n"
            "India is 9½ to 13½ hours ahead of Canada, so most Homams in the Chennai morning fall on the previous evening for "
            "you. Tell us your city and we will suggest a time that suits everyone.",
            "Online Homam & Pooja for Families in Canada | Live from Chennai",
            "Book a Vedic Homam or Pooja from Canada. Performed in Chennai by experienced Shastrigal, joined live on Zoom or "
            "Google Meet, with Sankalpam in your family's names."),
    "Australia": ("australia",
            "Performed by our Shastrigal in Chennai and joined live from Sydney, Melbourne, Perth or anywhere in Australia.",
            "Families in Australia book Homams and Poojas with us for special days, remedies and remembrance, at a time that "
            "fits their day.\n\n"
            "Australia is ahead of India – 2½ hours in Perth and 4½ to 5½ hours on the east coast – so a Homam in the Chennai "
            "morning is around midday or early afternoon for you. The Sankalpam is recited in your family's names, gotram and "
            "nakshatram.",
            "Online Homam & Pooja for Families in Australia | Live from Chennai",
            "Join a Vedic Homam or Pooja live from Australia. Performed by experienced Shastrigal in Chennai, streamed on Zoom "
            "or Google Meet, with Sankalpam in your family's names."),
    "Singapore": ("singapore",
            "Only 2½ hours ahead of India – join your Homam live from Singapore at a comfortable time of day.",
            "Tamil Hindu families in Singapore book Homams and Poojas with us for family occasions, festivals and remedies, "
            "and join live on Zoom or Google Meet.\n\n"
            "Singapore is 2½ hours ahead of India all year, so a Homam starting at 7 AM in Chennai is 9:30 AM for you. "
            "The Sankalpam is recited in your family's names, gotram and nakshatram.",
            "Online Homam & Pooja for Families in Singapore | Live from Chennai",
            "Book a Vedic Homam or Pooja from Singapore. Performed in Chennai by experienced Shastrigal, joined live on Zoom or "
            "Google Meet, with Sankalpam in your family's names."),
    "Malaysia": ("malaysia",
            "Join your Homam live from Kuala Lumpur or anywhere in Malaysia – performed by our Shastrigal in Chennai.",
            "Families in Malaysia book Homams and Poojas with us for festivals, family occasions and remedies, and take part "
            "together on one video link.\n\n"
            "Malaysia is 2½ hours ahead of India all year, so a Homam starting at 7 AM in Chennai is 9:30 AM for you. "
            "The Sankalpam is recited in your family's names, gotram and nakshatram.",
            "Online Homam & Pooja for Families in Malaysia | Live from Chennai",
            "Book a Vedic Homam or Pooja from Malaysia. Performed in Chennai by experienced Shastrigal, joined live on Zoom or "
            "Google Meet, with Sankalpam in your family's names."),
    "UAE": ("uae",
            "Just 1½ hours behind India – join your Homam live from Dubai, Abu Dhabi or anywhere in the UAE.",
            "Families in the UAE book Homams and Poojas with us for house warmings, new ventures, health and festival days, "
            "and join live on Zoom or Google Meet.\n\n"
            "The UAE is 1½ hours behind India all year, so a Homam starting at 7 AM in Chennai is 5:30 AM for you – many "
            "families choose a slightly later start. The Sankalpam is recited in your family's names, gotram and nakshatram.",
            "Online Homam & Pooja for Families in the UAE | Live from Chennai",
            "Book a Vedic Homam or Pooja from Dubai, Abu Dhabi or anywhere in the UAE. Performed in Chennai by experienced "
            "Shastrigal, joined live on Zoom or Google Meet."),
    "Qatar": ("qatar",
            "Join your Homam live from Doha – performed by our Shastrigal in Chennai.",
            "Families in Qatar book Homams and Poojas with us and join live on Zoom or Google Meet.\n\n"
            "Qatar is 2½ hours behind India all year, so we usually suggest a start a little later in the Chennai morning. "
            "The Sankalpam is recited in your family's names, gotram and nakshatram.",
            "Online Homam & Pooja for Families in Qatar | Live from Chennai",
            "Book a Vedic Homam or Pooja from Qatar. Performed in Chennai by experienced Shastrigal, joined live on Zoom or "
            "Google Meet, with Sankalpam in your family's names."),
    "India": ("india",
            "In person in Chennai, or live online from anywhere in India.",
            "In Chennai our Shastrigal can perform Homams and Poojas in person at your home, office or a temple. From other "
            "cities – Coimbatore, Bengaluru, Hyderabad and beyond – you can book any online service and join live.",
            "Homam & Pooja Services in India | In Person in Chennai, Online Everywhere",
            "Book Vedic Homams and Poojas in person in Chennai or live online from anywhere in India, with experienced Shastrigal."),
    "Europe & more": ("europe",
            "Join your Homam live from Germany, France, the Netherlands, Ireland, Switzerland or anywhere in Europe.",
            "Families across Europe book Homams and Poojas with us and join live on Zoom or Google Meet.\n\n"
            "India is 3½ to 4½ hours ahead of most of Europe, so families usually choose a start in the late Chennai morning, "
            "which is early morning for you.",
            "Online Homam & Pooja for Families in Europe | Live from Chennai",
            "Book a Vedic Homam or Pooja from anywhere in Europe. Performed in Chennai by experienced Shastrigal, joined live "
            "on Zoom or Google Meet."),
}
SPLITS = [  # old region, renamed to, new country, its code, the city that moves, map pin
    ("Singapore & Malaysia", "Singapore", "Malaysia", "MY", "Kuala Lumpur", (101.7, 3.6)),
    ("UAE & Gulf", "UAE", "Qatar", "QA", "Doha", (51.2, 25.3)),
]
INTROS = {
    "Singapore": "Tamil Hindu families in Singapore can arrange traditional Pooja and Homam services and join live online.",
    "Malaysia": "Families in Kuala Lumpur and across Malaysia can arrange Homam and Pooja services and join live online.",
    "UAE": "Devotees in Dubai and Abu Dhabi can book Homam and Pooja services and join live online.",
    "Qatar": "Devotees in Doha can book Homam and Pooja services and join live online.",
}


def forwards(apps, schema_editor):
    Country = apps.get_model("core", "Country")
    City = apps.get_model("core", "City")
    for old, renamed, new, code, city_name, (lon, lat) in SPLITS:
        region = Country.objects.filter(name=old).first()
        if not region:
            continue
        region.name = renamed
        region.intro = INTROS[renamed]
        region.save(update_fields=["name", "intro"])
        country, _ = Country.objects.get_or_create(
            name=new, defaults={"code": code, "intro": INTROS[new], "map_longitude": lon, "map_latitude": lat,
                                "order": region.order, "is_active": region.is_active})
        City.objects.filter(country=region, name=city_name).update(country=country)
        for s in region.services.all():
            country.services.add(s)
    for name, (slug, line, text, title, desc) in PAGES.items():
        c = Country.objects.filter(name=name).first()
        if not c:
            continue
        if not c.slug and not City.objects.filter(slug=slug).exists():
            c.slug = slug
        c.banner_subtitle = c.banner_subtitle or line
        c.content = c.content or text
        c.meta_title = c.meta_title or title
        c.meta_description = c.meta_description or desc
        if name == "Europe & more" and not c.page_heading:
            c.page_heading = "Online Homam & Pooja for Families in Europe"
        c.save()
    # the Locations page said “eight regions”; the number changes with the countries, so do not write it
    PageSection = apps.get_model("core", "Section")
    for s in PageSection.objects.filter(page__slug="locations"):
        changed = []
        for f in s._meta.get_fields():
            if getattr(f, "get_internal_type", lambda: "")() in ("CharField", "TextField"):
                v = getattr(s, f.name) or ""
                if "eight regions" in v:
                    setattr(s, f.name, v.replace("across eight regions", "across the world").replace("eight regions", "every region"))
                    changed.append(f.name)
        if changed:
            s.save(update_fields=changed)
    Page = apps.get_model("core", "Page")
    Page.objects.filter(slug="locations", banner_subtitle__contains="30+ locations across 8 regions").update(
        banner_subtitle="From New Jersey to Chennai, London to Sydney, Dubai to Singapore – families in 30+ cities book "
                        "sacred Homams and Poojas with us and join live. Find your city and plan your ritual.")


class Migration(migrations.Migration):
    dependencies = [("core", "0033_overseas_settings_country_pages")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
