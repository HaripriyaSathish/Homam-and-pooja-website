"""Lalitha Homam: its own picture (the old one was the Lalitha Sahasranama Navaratri 2026 banner)."""
from django.db import migrations


def apply(apps, schema_editor, back=False):
    apps.get_model("services", "Service").objects.filter(slug="lalitha-homam").update(
        image="services/lalitha.webp" if back else "services/svc-lalitha-homam.webp")


class Migration(migrations.Migration):
    dependencies = [("services", "0021_pictures_without_year")]
    operations = [migrations.RunPython(apply, lambda a, s: apply(a, s, back=True))]
