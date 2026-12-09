"""Monthly Homams: own pictures for Pradosham, Sankatahara Chaturthi, Amavasya and Pournami
(card, details page and Online Pooja page)."""
from django.db import migrations

PICTURES = {
    "monthly-pradosham-rudra-homam": "services/svc-monthly-pradosham.webp",
    "monthly-sankatahara-ganapathi-homam": "services/svc-monthly-sankatahara-chaturthi.webp",
    "monthly-amavasya-homam": "services/svc-monthly-amavasya.webp",
    "monthly-pournami-homam": "services/svc-monthly-pournami.webp",
}


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for slug, picture in PICTURES.items():
        Service.objects.filter(slug=slug).update(image=picture, online_image=picture)


class Migration(migrations.Migration):
    dependencies = [("services", "0028_soora_samharam_homam_prices")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
