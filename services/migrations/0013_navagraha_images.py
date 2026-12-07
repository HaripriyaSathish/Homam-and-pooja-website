"""Own pictures for the 9 Navagraha homams (files in media/services/)."""
from django.db import migrations

IMAGES = {
    "Surya Homam": "surya-homam.webp",
    "Chandra Homam": "chandra-homam.webp",
    "Angaraka (Chevvai) Homam": "angaraka-chevvai-homam.webp",
    "Budha Homam": "budha-homam.webp",
    "Guru (Brihaspati) Homam": "guru-brihaspati-homam.webp",
    "Shukra Homam": "shukra-homam.webp",
    "Shani Shanthi Homam": "shani-shanthi-homam.webp",
    "Rahu Homam": "rahu-homam.webp",
    "Ketu Homam": "ketu-homam.webp",
}


def set_images(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for name, file in IMAGES.items():
        Service.objects.filter(name=name).update(image=f"services/{file}")


class Migration(migrations.Migration):
    dependencies = [("services", "0012_homam_positions")]
    operations = [migrations.RunPython(set_images, migrations.RunPython.noop)]
