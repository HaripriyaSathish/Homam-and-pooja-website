"""Contact page: the map and “Get Directions” pointed at the Madambakkam area only; now at the full office address.
With the business name in front, Google opens the client's own Google Business listing.
A link the client has already changed in admin → Website Settings stays as it is."""
from urllib.parse import quote, quote_plus

from django.db import migrations

ADDRESS = ("Homam & Pooja Services, Shivalaya No 82 A, Dhenupuri Housing Colony, Anjaneyar Kovil Street, "
           "Madambakkam, Chennai 600126, Tamil Nadu, India")
MAP = f"https://maps.google.com/maps?q={quote(ADDRESS)}&z=17&output=embed"
DIRECTIONS = f"https://www.google.com/maps/dir/?api=1&destination={quote_plus(ADDRESS)}"


def forwards(apps, schema_editor):
    SiteSettings = apps.get_model("core", "SiteSettings")
    SiteSettings.objects.filter(map_embed_url__contains="q=Madambakkam%20Chennai%20600126").update(map_embed_url=MAP)
    SiteSettings.objects.filter(directions_url__endswith="destination=Madambakkam+Chennai+600126").update(
        directions_url=DIRECTIONS)


class Migration(migrations.Migration):

    dependencies = [("core", "0084_lakshmi_kubera_address")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
