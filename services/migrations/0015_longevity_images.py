"""Own pictures for the 4 Longevity / Shanthi homams (files in media/services/)."""
from django.db import migrations

IMAGES = {
    "Ugra Ratha Shanthi Homam": "ugra-ratha-shanthi-homam.webp",
    "Shashti Abda Poorthi Homam": "shashti-abda-poorthi-homam.webp",
    "Bhimaratha Shanthi Homam": "bhimaratha-shanthi-homam.webp",
    "Sathabhishekam Homam": "sathabhishekam-homam.webp",
}


def set_images(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for name, file in IMAGES.items():
        Service.objects.filter(name=name).update(image=f"services/{file}")


class Migration(migrations.Migration):
    dependencies = [("services", "0014_dosha_images")]
    operations = [migrations.RunPython(set_images, migrations.RunPython.noop)]
