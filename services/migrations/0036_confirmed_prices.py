"""Client review (December 2026): publish only confirmed prices.

Confirmed = the price lists the client sent:
  * Homams 1 / 2 / 3 Pandits – ₹11,501 / ₹15,499 / ₹18,499
  * Varahi & Pratyangira Devi Homams 2 / 4 / 5 Pandits – ₹15,501 / ₹23,499 / ₹29,499
  * Chandi Homam – Chandi Japam: Basic ₹65,000 / Medium ₹77,800 / Full ₹1,11,111
  * All Japams 2 / 4 / 6 Pandits – ₹11,501 / ₹15,499 / ₹19,499
  * Griha Pravesam 2 Pandits ₹15,800 / 4 Pandits ₹24,600
  * 48-day event package ₹36,500
  * Namakaranam – approved as it is
  * On-Call Cost services (Wedding, Kumbabhishekam, Longevity Homams) show no price anyway.
Every other service keeps its saved price in admin but shows “Price on Request” until the client confirms it
(admin → Services → tick “Price confirmed”).

Griha Pravesam's 2-Pandit package includes only selected Pooja items, so it gets its own “What is included” list
instead of the standard one.
"""
from decimal import Decimal

from django.db import migrations

CLIENT_SETS = [
    [("1 Pandit", 11501), ("2 Pandits", 15499), ("3 Pandits", 18499)],
    [("2 Pandits", 15501), ("4 Pandits", 23499), ("5 Pandits", 29499)],
    [("Basic Package", 65000), ("Medium Package", 77800), ("Full Package", 111111)],
    [("2 Pandits", 11501), ("4 Pandits", 15499), ("6 Pandits", 19499)],
    [("2 Pandits", 15800), ("4 Pandits", 24600)],
    [("48 Days Event Package", 36500)],
]
APPROVED_AS_IS = ["namakaranam"]   # matched inside the slug

GRIHA_INCLUDES = "\n".join([
    "Sankalpam in your name, gotram and nakshatram",
    "2 Pandits package: selected Pooja items only",
    "4 Pandits package: Pooja items (Pooja Samagri)",
    "Pandit Dakshina",
])


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    sets = [[(n, Decimal(p)) for n, p in s] for s in CLIENT_SETS]
    for s in Service.objects.prefetch_related("packages"):
        pkgs = [(p.name, p.price) for p in s.packages.all().order_by("order", "price") if p.is_active]
        confirmed = s.price_on_call or pkgs in sets or any(k in s.slug for k in APPROVED_AS_IS)
        if s.price_confirmed != confirmed:
            s.price_confirmed = confirmed
            s.save(update_fields=["price_confirmed"])
    # its old list said “All pooja samagri”, but the 2-Pandit package has only selected Pooja items
    Service.objects.filter(slug="griha-pravesam").update(includes=GRIHA_INCLUDES)


class Migration(migrations.Migration):
    dependencies = [("services", "0035_client_review_fields")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
