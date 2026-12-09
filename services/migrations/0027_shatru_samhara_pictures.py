"""Shatru Samhara Homam and the Soora Samharam Sankalpam: new pictures (card, details page, Online Pooja page)."""
from django.db import migrations

PICTURES = {
    # slug: (new picture, old picture, old Online Pooja picture)
    "shatru-samhara-homam-soora-samharam-2026-sankalpam": (
        "services/svc-shatru-samhara-soora-samharam-2026.webp",
        "services/svc-shatru-samhara-soora-samharam-sankalpam.webp",
        "services/online/online-shatru-samhara-soora-samharam-sankalpam.webp"),
    "shatru-samhara-homam": (
        "services/svc-shatru-samhara-homam-2026.webp",
        "services/durga_lion.webp",
        "services/online/online-shatru-samhara-homam.webp"),
}


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for slug, (new, _, _) in PICTURES.items():
        Service.objects.filter(slug=slug).update(image=new, online_image=new)


def backwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for slug, (_, old, old_online) in PICTURES.items():
        Service.objects.filter(slug=slug).update(image=old, online_image=old_online)


class Migration(migrations.Migration):
    dependencies = [("services", "0026_client_prices_dec_2026")]
    operations = [migrations.RunPython(forwards, backwards)]
