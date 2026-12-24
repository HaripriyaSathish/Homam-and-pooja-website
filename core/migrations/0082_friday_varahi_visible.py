"""Mantras → Chant by Day of the Week: Friday (Goddess Varahi) was saved but switched off.
Same as ticking “Visible” on that item in admin."""
from django.db import migrations


def show(apps, schema_editor):
    apps.get_model("core", "SectionItem").objects.filter(
        section__layout="mn_days", title="Friday", description="Goddess Varahi").update(is_active=True)


class Migration(migrations.Migration):

    dependencies = [("core", "0081_one_package_wording")]

    operations = [migrations.RunPython(show, migrations.RunPython.noop)]
