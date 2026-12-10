"""Footer YouTube icon + the home page "Watch More on YouTube" button → the Shastrigal channel."""
from django.db import migrations

YOUTUBE = "https://www.youtube.com/@HomamPoojaService"


def forwards(apps, schema_editor):
    SiteSettings = apps.get_model("core", "SiteSettings")
    # only fills an empty link, so a link typed in admin is kept
    SiteSettings.objects.filter(youtube_url="").update(youtube_url=YOUTUBE)
    Section = apps.get_model("core", "Section")
    Section.objects.filter(layout="videos", button_link__in=["https://www.youtube.com/", "https://www.youtube.com"]) \
        .update(button_link=YOUTUBE)


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0023_client_update_dec_2026"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
