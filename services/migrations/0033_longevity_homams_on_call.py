"""Client request: the four Longevity / Shanthi Homams are performed in person only, with no fixed price
(“On-Call Cost”). Every Kumbabhishekam service also shows only “On-Call Cost”."""
from django.db import migrations
from django.db.models import Q

LONGEVITY = ["ugra-ratha-shanthi-homam", "shashti-abda-poorthi-homam", "bhimaratha-shanthi-homam", "sathabhishekam-homam"]


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    for s in Service.objects.filter(slug__in=LONGEVITY):
        s.online_enabled, s.offline_enabled, s.mode = False, True, "offline"
        s.price_on_call = True
        s.price_note = "Performed in person by our Shastrigal. Pooja Samagri & Pandit Dakshina included."
        s.save()
    Service.objects.filter(Q(category__slug="kumbabhishekam") | Q(name__icontains="kumbabhishekam")).update(price_on_call=True)


class Migration(migrations.Migration):
    dependencies = [("services", "0032_homam_1_2_3_pandits")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
