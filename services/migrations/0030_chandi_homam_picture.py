"""Chandi Homam – Chandi Japam: new picture (card, details page and Online Pooja page)."""
from django.db import migrations

PICTURE = "services/svc-chandi-homam-2026.webp"


def forwards(apps, schema_editor):
    apps.get_model("services", "Service").objects.filter(slug="chandi-homam").update(image=PICTURE, online_image=PICTURE)


class Migration(migrations.Migration):
    dependencies = [("services", "0029_monthly_homam_pictures")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
