"""Own pictures for the 10 new Deity Specific homams (files in media/services/)."""
from django.db import migrations

IMAGES = {
    "Sharabeshwara Homam": "sharabeshwara-homam.webp",
    "Hayagriva Homam": "hayagriva-homam.webp",
    "Sri Sukta Homam": "sri-sukta-homam.webp",
    "Gayatri Homam": "gayatri-homam.webp",
    "Ayyappa (Maha Sastha) Homam": "ayyappa-maha-sastha-homam.webp",
    "Putra Kameshti Homam": "putra-kameshti-homam.webp",
    "Kanakadhara Homam": "kanakadhara-homam.webp",
    "Maha Rudra (Ati Rudra) Homam": "maha-rudra-ati-rudra-homam.webp",
    "Surya Narayana Homam": "surya-narayana-homam.webp",
    "Vancha Kalpalatha Ganapathi Homam": "vancha-kalpalatha-ganapathi-homam.webp",
}


def set_images(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for name, file in IMAGES.items():
        Service.objects.filter(name=name).update(image=f"services/{file}")


class Migration(migrations.Migration):
    dependencies = [("services", "0015_longevity_images")]
    operations = [migrations.RunPython(set_images, migrations.RunPython.noop)]
