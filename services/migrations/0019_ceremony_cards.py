"""Ceremonies cards use the pictures from shastrigal.net/services/ceremonies/:
Naming ceremony -> Birth & Child picture, Hindu Wedding -> Marriage picture,
Griha Pravesam -> House & Property picture (files in media/services/ceremony-*.webp)."""
from django.db import migrations

PICTURES = {
    "ceremony-naming-ceremony-namakaranam-pooja": ("services/ceremony-child.webp", "sections/pexels_child.webp"),
    "vivaham-wedding-ceremony": ("services/ceremony-marriage.webp", "sections/pexels_wedding.webp"),
    "griha-pravesam": ("services/ceremony-house.webp", "services/griha-pravesam.webp"),
}


def apply(apps, schema_editor, back=False):
    Service = apps.get_model("services", "Service")
    for slug, (new, old) in PICTURES.items():
        Service.objects.filter(slug=slug).update(image=old if back else new)


class Migration(migrations.Migration):
    dependencies = [("services", "0018_ceremonies")]
    operations = [migrations.RunPython(apply, lambda a, s: apply(a, s, back=True))]
