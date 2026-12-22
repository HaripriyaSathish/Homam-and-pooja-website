"""Events page: the labels that were fixed in the templates now live in their sections, with the same words."""
from django.db import migrations

FIELDS = {
    "ev_featured": {"button2_text": "All Events"},
    "ev_steps": {"extra_text": "Step"},
    "ev_receive": {"extra_text": "Offered", "button2_text": "in your name"},
    "ev_time": {"sub_heading": "India", "button2_text": "Ritual time"},
    "ev_notify": {"extra_text": "We only use these details to tell you about new events."},
}
NOTIFY_WORDS = [
    ("name", "Your name"), ("contact", "WhatsApp number (with country code) or email"), ("country", "Your country"),
    ("other", "Other country"), ("thanks", "Thank you! We will message you as soon as booking opens for our next event."),
    ("error", "Please add your name, a WhatsApp number or email, and your country."),
]


def fill(apps, schema_editor):
    Section = apps.get_model("core", "Section")
    SectionItem = apps.get_model("core", "SectionItem")
    for layout, values in FIELDS.items():
        for sec in Section.objects.filter(layout=layout):
            changed = [f for f, v in values.items() if not getattr(sec, f)]
            for f in changed:
                setattr(sec, f, values[f])
            if changed:
                sec.save(update_fields=changed)
    for sec in Section.objects.filter(layout="ev_notify"):
        if not sec.items.exists():
            for n, (key, text) in enumerate(NOTIFY_WORDS, 1):
                SectionItem.objects.create(section=sec, title=text, value=key, order=n, is_active=True)


class Migration(migrations.Migration):
    dependencies = [("core", "0054_event_featured_labels")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
