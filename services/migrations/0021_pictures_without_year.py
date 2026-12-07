"""New pictures without "2026" for Shatru Samhara (Soora Samharam) and Lalitha Sahasranama (Navaratri),
on the Services card and the Online Pooja card."""
from django.db import migrations

PICTURES = {
    "shatru-samhara-homam-soora-samharam-2026-sankalpam": "shatru-samhara-soora-samharam-sankalpam",
    "lalitha-sahasranama-parayanam-navaratri-2026": "lalitha-sahasranama-parayanam-navaratri",
}


def apply(apps, schema_editor, back=False):
    Service = apps.get_model("services", "Service")
    for slug, name in PICTURES.items():
        file = slug if back else name
        Service.objects.filter(slug=slug).update(
            image=f"services/svc-{file}.webp", online_image=f"services/online/online-{file}.webp")


class Migration(migrations.Migration):
    dependencies = [("services", "0020_names_without_year")]
    operations = [migrations.RunPython(apply, lambda a, s: apply(a, s, back=True))]
