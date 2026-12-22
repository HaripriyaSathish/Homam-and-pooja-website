"""Contact form: its hints and messages are now small words of the Contact page's form section."""
from django.db import migrations


def fill(apps, schema_editor):
    from core.section_words import fill_missing
    fill_missing(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [("core", "0065_more_small_words")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
