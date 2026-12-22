"""Service page: the phone bar's words join the labels box."""
from django.db import migrations


def fill(apps, schema_editor):
    from core.section_words import fill_missing
    fill_missing(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [("core", "0070_service_labels")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
