"""Client correction: Homams are 1 / 2 / 3 Pandits – ₹11,500 / ₹15,000 / ₹18,000
(were 1 / 3 / 5 Pandits – ₹11,501 / ₹15,499 / ₹18,499). Home page “Starting from” and the FAQ follow."""
from decimal import Decimal

from django.db import migrations

OLD = [("1 Pandit", 11501), ("3 Pandits", 15499), ("5 Pandits", 18499)]
NEW = [("1 Pandit", 11500), ("2 Pandits", 15000), ("3 Pandits", 18000)]


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    ServicePackage = apps.get_model("services", "ServicePackage")
    Section = apps.get_model("core", "Section")
    SectionItem = apps.get_model("core", "SectionItem")

    old = [(n, Decimal(p)) for n, p in OLD]
    for s in Service.objects.prefetch_related("packages"):
        if [(p.name, p.price) for p in s.packages.all().order_by("order")] != old:
            continue
        s.packages.all().delete()
        for i, (name, price) in enumerate(NEW, 1):
            ServicePackage.objects.create(service=s, name=name, price=Decimal(price), order=i)
        s.price, s.max_price = Decimal(NEW[0][1]), Decimal(NEW[-1][1])
        s.save()

    Section.objects.filter(page__slug="home", layout="pricing_split", extra_text="₹11,501").update(extra_text="₹11,500")
    for item in SectionItem.objects.filter(description__contains="₹11,501 (1 Pandit)"):
        item.description = item.description.replace("₹11,501 (1 Pandit)", "₹11,500 (1 Pandit)")
        item.save()


class Migration(migrations.Migration):
    dependencies = [("services", "0031_chandi_japam_picture"), ("core", "0023_client_update_dec_2026")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
