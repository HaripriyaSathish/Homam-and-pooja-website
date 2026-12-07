"""Own pictures for the 7 Dosha Nivarana homams (files in media/services/)."""
from django.db import migrations

IMAGES = {
    "Thila Homam": "thila-homam.webp",
    "Sarpa Shanthi (Naga Dosha) Homam": "sarpa-shanthi-naga-dosha-homam.webp",
    "Kala Sarpa Dosha Homam": "kala-sarpa-dosha-homam.webp",
    "Kuja Dosha Nivarana Homam": "kuja-dosha-nivarana-homam.webp",
    "Bala Graha Shanthi Homam": "bala-graha-shanthi-homam.webp",
    "Nakshatra Shanthi (Janma Nakshatra) Homam": "nakshatra-shanthi-homam.webp",
    "Kooshmanda Homam": "kooshmanda-homam.webp",
}


def set_images(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for name, file in IMAGES.items():
        Service.objects.filter(name=name).update(image=f"services/{file}")


class Migration(migrations.Migration):
    dependencies = [("services", "0013_navagraha_images")]
    operations = [migrations.RunPython(set_images, migrations.RunPython.noop)]
