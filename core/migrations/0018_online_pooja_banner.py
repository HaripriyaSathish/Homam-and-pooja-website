"""Banner picture for the Online Pooja page (admin → Website Pages → Online Pooja).
Only fills it in when the page has no banner yet, so a picture chosen in admin is kept."""
from django.db import migrations

IMAGE = "banners/online_pooja_banner.webp"
ALT = "Sacred homam fire with a brass lamp and flowers on a maroon background with golden mandalas, for online pooja"


def forwards(apps, schema_editor):
    Page = apps.get_model("core", "Page")
    page = Page.objects.filter(slug="online-pooja").first()
    if page and not page.banner_image:
        page.banner_image = IMAGE
        if not page.banner_image_alt:
            page.banner_image_alt = ALT
        page.save(update_fields=["banner_image", "banner_image_alt"])


def backwards(apps, schema_editor):
    Page = apps.get_model("core", "Page")
    Page.objects.filter(slug="online-pooja", banner_image=IMAGE).update(banner_image="", banner_image_alt="")


class Migration(migrations.Migration):
    dependencies = [("core", "0017_footer_credit_link")]
    operations = [migrations.RunPython(forwards, backwards)]
