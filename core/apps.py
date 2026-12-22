from django.apps import AppConfig
from django.db.models.signals import post_migrate


def _load_wording(sender, verbosity=1, **kwargs):
    """After migrate: add any missing website texts (Words & labels) with their original wording."""
    from django.db import connection
    if "core_wording" not in connection.introspection.table_names():
        return
    from .management.commands.sync_wording import load_defaults
    load_defaults(verbosity)


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    verbose_name = "1. Website Content (Pages, Sections, Banners)"

    def ready(self):
        post_migrate.connect(_load_wording, sender=self)
