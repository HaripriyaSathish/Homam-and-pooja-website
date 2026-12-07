"""Mahalakshmi Homam: its own picture (card, details page and cart)."""
from django.db import migrations


def apply(apps, schema_editor, back=False):
    apps.get_model("services", "Service").objects.filter(slug="mahalakshmi-homam").update(
        image="services/radiant_lotus_goddess_in_temple_splendor.webp" if back else "services/svc-mahalakshmi-homam.webp")


class Migration(migrations.Migration):
    dependencies = [("services", "0023_lalitha_japam_picture")]
    operations = [migrations.RunPython(apply, lambda a, s: apply(a, s, back=True))]
