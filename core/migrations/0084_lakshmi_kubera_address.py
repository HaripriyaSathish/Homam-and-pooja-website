"""Corrects the spelling in one service address: /services/laxhmi-kubera-pooja/ → /services/lakshmi-kubera-pooja/.
The misspelled address, and the one from the old website, both forward (301) to the corrected one."""
from django.db import migrations

OLD, NEW = "laxhmi-kubera-pooja", "lakshmi-kubera-pooja"


def rename(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    if Service.objects.filter(slug=NEW).exists() or not Service.objects.filter(slug=OLD).exists():
        return
    Service.objects.filter(slug=OLD).update(slug=NEW)
    OldAddress = apps.get_model("core", "OldAddress")
    OldAddress.objects.filter(new_url=f"/services/{OLD}/").update(new_url=f"/services/{NEW}/")
    OldAddress.objects.update_or_create(old_path=f"/services/{OLD}/",
                                        defaults={"new_url": f"/services/{NEW}/", "is_active": True})


class Migration(migrations.Migration):

    dependencies = [("core", "0083_more_currencies"), ("services", "0052_mandala_48_days_text")]

    operations = [migrations.RunPython(rename, migrations.RunPython.noop)]
