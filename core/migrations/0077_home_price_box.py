"""Home price box: ₹11,501 is clearly the Homam price, with an Online Poojas button beside it."""
from django.db import migrations


def forwards(apps, schema_editor):
    from core.section_words import fill_missing
    fill_missing(apps, schema_editor)
    Section = apps.get_model("core", "Section")
    for s in Section.objects.filter(layout="pricing_split", page__slug="home"):
        if (s.button2_text or "").strip().upper() == "STARTING FROM":
            s.button2_text = "HOMAMS FROM"
        if s.description == "Choose from our Homam and Pooja services, arranged online with experienced Vedic priests.":
            s.description = "Homam prices include Pooja Samagri and Pandit Dakshina."
        s.save()


class Migration(migrations.Migration):
    dependencies = [("core", "0076_launch_review_content")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
