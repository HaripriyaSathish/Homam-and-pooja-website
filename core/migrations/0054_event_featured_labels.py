from django.db import migrations


def fill(apps, schema_editor):
    Section = apps.get_model("core", "Section")
    Section.objects.filter(layout="ev_featured", extra_text="").update(extra_text="Price")
    Section.objects.filter(layout="ev_featured", button_text="").update(button_text="View Details")


class Migration(migrations.Migration):
    dependencies = [("core", "0053_country_page_sections")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
