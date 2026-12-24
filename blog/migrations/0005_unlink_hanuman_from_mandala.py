"""The 48-day Mandala Pooja page showed the Hanuman Ashtothram article under “Read More”. The import had linked them only
because one of the 108 names contains the letters “mandala”. With no article linked, the block is not shown."""
from django.db import migrations


def unlink(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    service = Service.objects.filter(slug="mandala-pooja-48-days-online").first()
    post = apps.get_model("blog", "Post").objects.filter(slug="hanuman-ashtothram-mantra").first()
    if service and post:
        post.related_services.remove(service)


class Migration(migrations.Migration):

    dependencies = [("blog", "0004_blog_banner_and_festivals"), ("services", "0052_mandala_48_days_text")]

    operations = [migrations.RunPython(unlink, migrations.RunPython.noop)]
