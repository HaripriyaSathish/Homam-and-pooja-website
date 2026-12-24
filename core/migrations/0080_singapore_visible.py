"""Singapore's city was switched off, so the Locations page showed “0 locations” and no clock for Singapore.
Same as ticking “Visible” in admin → Locations – Cities & States → Singapore."""
from django.db import migrations


def show(apps, schema_editor):
    apps.get_model("core", "City").objects.filter(slug="singapore-singapore").update(is_active=True)


class Migration(migrations.Migration):

    dependencies = [("core", "0079_enquiry_country")]

    operations = [migrations.RunPython(show, migrations.RunPython.noop)]
