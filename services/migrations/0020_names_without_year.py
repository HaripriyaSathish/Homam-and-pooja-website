"""Card titles without the year "2026" (web addresses unchanged so old links keep working)."""
from django.db import migrations

NAMES = {
    "shatru-samhara-homam-soora-samharam-2026-sankalpam": "Shatru Samhara Homam – Soora Samharam Sankalpam",
    "lalitha-sahasranama-parayanam-navaratri-2026": "Lalitha Sahasranama Parayanam – Navaratri",
    "mahalaya-paksha-pitru-shanti-daan-2026": "Mahalaya Paksha Pitru Shanti Daan",
}
OLD = {
    "shatru-samhara-homam-soora-samharam-2026-sankalpam": "Shatru Samhara Homam – Soora Samharam 2026 Sankalpam",
    "lalitha-sahasranama-parayanam-navaratri-2026": "Lalitha Sahasranama Parayanam – Navaratri 2026",
    "mahalaya-paksha-pitru-shanti-daan-2026": "Mahalaya Paksha Pitru Shanti Daan 2026",
}


def rename(names):
    def run(apps, schema_editor):
        Service = apps.get_model("services", "Service")
        for slug, name in names.items():
            Service.objects.filter(slug=slug).update(name=name)
    return run


class Migration(migrations.Migration):
    dependencies = [("services", "0019_ceremony_cards")]
    operations = [migrations.RunPython(rename(NAMES), rename(OLD))]
