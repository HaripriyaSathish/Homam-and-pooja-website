"""The old “2 – 3 hours” typed into 29 services (including Kumbabhishekam, the 48-day Mandala Pooja and the
wedding) hid the correct duration. Clear it so each page shows the standard duration for its ritual
(services/content.py). Admin can still type a duration for any service."""
from django.db import migrations


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    Service.objects.filter(duration__in=["2 – 3 hours", "2 - 3 hours", "2–3 hours"]).update(duration="")


class Migration(migrations.Migration):
    dependencies = [("services", "0039_service_samagri_related")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
