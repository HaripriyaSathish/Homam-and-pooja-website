"""Four old gallery photos were small, low-quality copies (300–480 px) of photos the client sent again
in full quality (added in 0046). The small copies are removed; the full-quality ones stay:
  shas.webp  -> homam-rising-fire.webp        shas1.webp -> purnahuti-silk-offering.webp
  shas2.webp -> homam-priest-chanting.webp    shas3.webp -> deity-altar-kalasams.webp"""
from django.db import migrations

DUPLICATES = ["gallery/shas.webp", "gallery/shas1.webp", "gallery/shas2.webp", "gallery/shas3.webp"]


def remove_duplicates(apps, schema_editor):
    apps.get_model("core", "GalleryImage").objects.filter(image__in=DUPLICATES).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0047_gallery_photo_help_text")]
    operations = [migrations.RunPython(remove_duplicates, migrations.RunPython.noop)]
