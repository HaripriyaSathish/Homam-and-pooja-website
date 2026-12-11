"""A banner picture for each country page (media/locations/banner_<slug>.webp) – only where none is uploaded yet."""
from pathlib import Path

from django.conf import settings
from django.db import migrations

ALT = {
    "usa": "Priest performing a Homam beside the sacred fire, with a temple gopuram behind",
    "uk": "Brass oil lamp with flowers in a temple hall, with the Om symbol",
    "canada": "Homam fire burning before a decorated deity in a temple",
    "australia": "Goddess Lakshmi seated on a lotus in a golden temple with lamps",
    "singapore": "Priest offering ghee into the Homam fire among brass lamps",
    "malaysia": "Sacred Homam fire before a garlanded deity, with smoke rising",
    "uae": "Homam fire with flowers and a brass lamp on a deep red background",
    "qatar": "Homam fire in a brass kundam with oil lamps and marigolds",
    "india": "Lord Ganesha idol with lamps and flowers in a temple",
    "europe": "Devotee joining a live online pooja on a laptop at home beside a Ganesha idol",
}


def forwards(apps, schema_editor):
    Country = apps.get_model("core", "Country")
    folder = Path(settings.MEDIA_ROOT) / "locations"
    for c in Country.objects.filter(banner_image="").exclude(slug__isnull=True).exclude(slug=""):
        if (folder / f"banner_{c.slug}.webp").exists():
            c.banner_image = f"locations/banner_{c.slug}.webp"
            c.banner_image_alt = c.banner_image_alt or ALT.get(c.slug, "")
            c.save(update_fields=["banner_image", "banner_image_alt"])


class Migration(migrations.Migration):
    dependencies = [("core", "0035_country_banner_image")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
