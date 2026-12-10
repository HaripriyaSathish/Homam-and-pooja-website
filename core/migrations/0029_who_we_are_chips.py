"""About – “Who We Are”: three highlight chips under the text (admin → Page Sections → Who We Are → items).
They only repeat what the paragraph already says – no new claims."""
from django.db import migrations

CHIPS = [("Experienced Vedic Priests", "self_improvement"),
         ("Families Worldwide", "public"),
         ("Authentic Vedic Rituals", "local_fire_department")]


def forwards(apps, schema_editor):
    Section = apps.get_model("core", "Section")
    SectionItem = apps.get_model("core", "SectionItem")
    who = Section.objects.filter(page__slug="about", layout="who_we_are").first()
    if who and not who.items.exists():
        for i, (title, icon) in enumerate(CHIPS, 1):
            SectionItem.objects.create(section=who, order=i, title=title, icon=icon)


class Migration(migrations.Migration):
    dependencies = [("core", "0028_about_seo_content")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
