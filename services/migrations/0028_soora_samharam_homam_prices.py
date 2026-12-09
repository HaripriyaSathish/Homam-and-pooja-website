"""Shatru Samhara Homam – Soora Samharam Sankalpam: same prices as every Homam
(1 / 3 / 5 Pandits – ₹11,501 / ₹15,499 / ₹18,499, Pooja Samagri & Pandit Dakshina included)."""
from decimal import Decimal

from django.db import migrations

SLUG = "shatru-samhara-homam-soora-samharam-2026-sankalpam"
PACKAGES = [("1 Pandit", 11501), ("3 Pandits", 15499), ("5 Pandits", 18499)]
INCLUDED = "Pooja items (Pooja Samagri) and Pandit Dakshina are included in all packages."
INCLUDED_SENTENCE = ("All our packages include the Pooja items (Pooja Samagri) and the Pandit Dakshina – "
                     "there is nothing extra to buy or pay to the priests.")


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    ServicePackage = apps.get_model("services", "ServicePackage")
    s = Service.objects.filter(slug=SLUG).first()
    if not s:
        return
    s.packages.all().delete()
    for i, (name, price) in enumerate(PACKAGES, 1):
        ServicePackage.objects.create(service=s, name=name, price=Decimal(price), order=i)
    s.price, s.max_price = Decimal(PACKAGES[0][1]), Decimal(PACKAGES[-1][1])
    s.package_label = "Number Of Pandits"
    s.price_note = INCLUDED
    if INCLUDED_SENTENCE not in (s.description or ""):
        s.description = ((s.description or "").strip() + "\n\n" + INCLUDED_SENTENCE).strip()
    s.save()


class Migration(migrations.Migration):
    dependencies = [("services", "0027_shatru_samhara_pictures")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
