"""Home page: “STARTING FROM” and “Based on … reviews” now live in their sections, with the same words."""
from django.db import migrations


def fill(apps, schema_editor):
    Section = apps.get_model("core", "Section")
    Section.objects.filter(layout="pricing_split", button2_text="").update(button2_text="STARTING FROM")
    Section.objects.filter(layout="reviews", extra_text="").update(extra_text="Based on {count} reviews")


class Migration(migrations.Migration):
    dependencies = [("core", "0058_decorative_pictures")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
