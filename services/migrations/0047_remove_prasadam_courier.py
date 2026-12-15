"""Client (Dec 2026): no Prasadam courier. Remove the courier lines from the services' texts."""
import re

from django.db import migrations

INCLUDE_LINE = "Prasadam (courier on request)"
SENTENCES = ["Prasadam can be couriered after the ritual."]
# Vasanta Navaratri: the silver coin + prasad offer depended on the courier, so the whole paragraph goes.
VASANTA_PARAGRAPH = re.compile(r"\n*For those who book their stay for the Vasant Navratri Pooja.*?courier service may not be available\.",
                               re.S)


def remove_courier(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for s in Service.objects.all():
        changed = []
        lines = s.includes.splitlines()
        kept = [line for line in lines if line.strip() != INCLUDE_LINE]
        if kept != lines:
            s.includes = "\n".join(kept)
            changed.append("includes")
        text = s.description
        for sentence in SENTENCES:
            text = text.replace(" " + sentence, "").replace(sentence, "")
        text = VASANTA_PARAGRAPH.sub("", text).rstrip()
        if text != s.description.rstrip():
            s.description = text
            changed.append("description")
        if changed:
            s.save(update_fields=changed)
    Package = apps.get_model("services", "ServicePackage")
    for pk in Package.objects.filter(description__icontains="prasadam courier"):
        pk.description = pk.description.replace(" and prasadam courier", "").replace(", extra priests", " and extra priests")
        pk.save(update_fields=["description"])


class Migration(migrations.Migration):
    dependencies = [("services", "0046_deity_sections")]
    operations = [migrations.RunPython(remove_courier, migrations.RunPython.noop)]
