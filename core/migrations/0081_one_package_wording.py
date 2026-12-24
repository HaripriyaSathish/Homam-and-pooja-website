"""Service pages: a service with one fixed package (48-day Mandala Pooja) no longer asks for a number of Pandits, and
online-only services no longer mention in-person bookings. Only the original wording is replaced – anything the client
has rewritten in admin stays as it is."""
from django.db import migrations

CHANGES = [  # (old, new) – inside the items of admin → Service page (every Homam / Pooja)
    ("Choose the number of Pandits and book online, or message us on WhatsApp.",
     "[package choice: Choose the number of Pandits and book online][one package: Book the package online], "
     "or message us on WhatsApp."),
    ("{duration}. The exact time depends on the number of Pandits and the rituals you choose; we confirm it when we fix the date.",
     "{duration}. [package choice: The exact time depends on the number of Pandits and the rituals you choose; we confirm it "
     "when we fix the date.][one package: We confirm the start date and timings with you after you book.]"),
    ("{price}, depending on the package. The price",
     "{price}[package choice: , depending on the package]. The price"),
    ("No, not for online bookings – we arrange all the materials. For in-person bookings our team confirms the list with you.",
     "No[in person offered: , not for online bookings] – we arrange all the materials."
     "[in person offered:  For in-person bookings our team confirms the list with you.]"),
]


def forwards(apps, schema_editor):
    from core.section_words import fill_missing
    fill_missing(apps, schema_editor)
    SectionItem = apps.get_model("core", "SectionItem")
    for item in SectionItem.objects.filter(section__page__slug="service-page"):
        text = item.description or ""
        for old, new in CHANGES:
            text = text.replace(old, new)
        if text != (item.description or ""):
            item.description = text
            item.save(update_fields=["description"])


class Migration(migrations.Migration):

    dependencies = [("core", "0080_singapore_visible")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
