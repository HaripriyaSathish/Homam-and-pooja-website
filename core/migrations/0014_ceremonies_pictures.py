"""Ceremonies page: Birth & Child, Marriage and House & Property sections use the pictures from
shastrigal.net/services/ceremonies/ (the same pictures as the Naming, Wedding and Griha Pravesam cards)."""
from django.db import migrations

PICTURES = {
    "Birth & Child Ceremonies": ("services/ceremony-child.webp", "sections/pexels_child.webp"),
    "Marriage Ceremonies": ("services/ceremony-marriage.webp", "sections/pexels_wedding.webp"),
    "House & Property Ceremonies": ("services/ceremony-house.webp", "sections/pexels_house.webp"),
}


def apply(apps, schema_editor, back=False):
    Section = apps.get_model("core", "Section")
    for heading, (new, old) in PICTURES.items():
        Section.objects.filter(page__slug="ceremonies", heading=heading).update(image=old if back else new)


class Migration(migrations.Migration):
    dependencies = [("core", "0013_more_countries")]
    operations = [migrations.RunPython(apply, lambda a, s: apply(a, s, back=True))]
