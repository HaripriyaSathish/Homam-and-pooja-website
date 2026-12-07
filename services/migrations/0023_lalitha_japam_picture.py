"""Lalitha Sahasranama Japam: its own picture (the old one was the Navaratri 2026 banner)."""
from django.db import migrations


def apply(apps, schema_editor, back=False):
    apps.get_model("services", "Service").objects.filter(slug="lalitha-sahasranama-japam").update(
        image="services/lalitha.webp" if back else "services/svc-lalitha-sahasranama-japam.webp")


class Migration(migrations.Migration):
    dependencies = [("services", "0022_lalitha_homam_picture")]
    operations = [migrations.RunPython(apply, lambda a, s: apply(a, s, back=True))]
