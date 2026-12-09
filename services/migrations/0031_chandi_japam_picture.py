"""Chandi Japam: the same picture as Chandi Homam – Chandi Japam (card, details page and Online Pooja page)."""
from django.db import migrations

PICTURE = "services/svc-chandi-homam-2026.webp"


def forwards(apps, schema_editor):
    apps.get_model("services", "Service").objects.filter(slug="chandi-japam").update(image=PICTURE, online_image=PICTURE)


class Migration(migrations.Migration):
    dependencies = [("services", "0030_chandi_homam_picture")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
