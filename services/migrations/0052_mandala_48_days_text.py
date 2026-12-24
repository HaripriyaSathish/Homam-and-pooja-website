"""48-day Mandala Pooja: its own text described a Homam and offered an in-person visit, but it is one online package.
Only the original wording is replaced – anything rewritten in admin stays as it is."""
from django.db import migrations

CHANGES = {
    "description": [
        ("Mandala Pooja – 48 Days Online is performed by our experienced Vedic priests strictly according to the Agama and "
         "Vedic traditions. Every step – sankalpam, kalasa sthapanam, mantra japam, homam and poornahuti – is done with "
         "devotion on your behalf.",
         "Mandala Pooja – 48 Days Online is 48 days of daily worship, performed on your behalf by our experienced Vedic "
         "priests according to the Agama and Vedic traditions. It begins with Ganapathi Pooja and the Sankalpam in your name, "
         "gotram and nakshatram, continues with daily pooja, archana and naivedyam, and concludes on day 48 with a special "
         "pooja, Poornahuti and Maha Deeparadhana."),
        ("from anywhere in the world, or invite our priests to perform it in person.", "from anywhere in the world."),
    ],
    "includes": [("All pooja samagri and homam materials", "All pooja samagri (materials)")],
}


def forwards(apps, schema_editor):
    for s in apps.get_model("services", "Service").objects.filter(slug="mandala-pooja-48-days-online"):
        for field, pairs in CHANGES.items():
            text = (getattr(s, field) or "").replace("\r\n", "\n")
            for old, new in pairs:
                text = text.replace(old, new)
            setattr(s, field, text)
        s.save(update_fields=list(CHANGES))


class Migration(migrations.Migration):

    dependencies = [("services", "0051_price_minimum_one")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
