"""Client review: only accurate claims. Removes another business's name copied into the Drishti Durga Homam text,
and the “100% … cured from dreadful diseases” guarantee on the Mrityunjaya Homam / Japam."""
from django.db import migrations

FIXES = [
    (" Vaidheegam Iyer performs all kind of pariharam pooja and homam.", ""),
    ("This homam 100% has the power to prolong the lifetime and helps to get cured from dreadful diseases.",
     "This homam is traditionally performed with prayers for long life and good health."),
    ("This Japam 100% has the power to prolong the lifetime and helps to get cured from dreadful diseases.",
     "This Japam is traditionally performed with prayers for long life and good health."),
]


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for s in Service.objects.filter(slug__in=["drishti-durga-homam", "maha-mrityunjaya-homam", "mrityunjaya-japam"]):
        for f in ("short_description", "description", "meta_description"):
            text = getattr(s, f) or ""
            for old, new in FIXES:
                text = text.replace(old, new)
            setattr(s, f, text)
        s.save(update_fields=["short_description", "description", "meta_description"])


class Migration(migrations.Migration):
    dependencies = [("services", "0036_confirmed_prices")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
