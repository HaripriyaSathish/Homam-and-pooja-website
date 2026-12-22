"""Small words: put back spaces an admin save trimmed (“ and ”, “ or ”…), and the contact form's original pooja hint."""
from django.db import migrations


def fix(apps, schema_editor):
    from core.section_words import SECTION_WORDS
    Section = apps.get_model("core", "Section")
    for s in Section.objects.exclude(words={}):
        base = {k: t for k, _l, t in SECTION_WORDS.get(s.layout, [])}
        words, changed = dict(s.words or {}), False
        for key, value in words.items():
            d = base.get(key)
            if d and d != d.strip() and value == d.strip():
                words[key], changed = d, True
        if s.layout == "contact_form" and words.get("pooja") == "Example: Ganapathi Homam, Chandi Homam, Parihara Pooja":
            words["pooja"], changed = base["pooja"], True
        if changed:
            s.words = words
            s.save(update_fields=["words"])


class Migration(migrations.Migration):
    dependencies = [("core", "0073_words_long_text")]
    operations = [migrations.RunPython(fix, migrations.RunPython.noop)]
