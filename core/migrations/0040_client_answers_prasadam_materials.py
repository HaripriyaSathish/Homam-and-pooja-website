"""Client answers (Dec 2026): no Prasadam courier for international clients (India only, divine blessings abroad);
ritual materials cost nothing for online rituals; ritual duration varies by Homam / Pooja.
Text is changed only where it still matches what was there before, so edits made in admin are kept."""
from django.db import migrations

OLD_COST = ("Free within India. For other countries the courier is charged at actual cost (usually ₹1,500 – ₹3,000), "
            "and we tell you the amount before we send it.")
OLD_NOTE = ("Cooked prasadam cannot be sent overseas because of customs rules. Any customs duty or tax charged in your "
            "country is paid when the parcel is delivered.")

ITEMS = [  # (page slug, layout, title, old text, new text)
    ("services", "svc_included", "Ritual Materials",
     "Our team tells you which samagri is arranged by us and what the family should keep ready.",
     "For online rituals, all samagri (ritual materials) is arranged by us at no cost. For rituals at your home, "
     "our team tells you what to keep ready."),
    ("services", "faq", "How long does a ritual take?",
     "Timing depends on the ritual. Our team will tell you the usual duration of your chosen ritual when you book.",
     "The duration varies from one Homam or Pooja to another. Our team will tell you the usual timing of your "
     "chosen ritual when you book."),
    ("services", "faq", "What do I need to arrange?",
     "Our team will tell you what to keep ready before your ritual.",
     "For online rituals, nothing: all ritual materials are arranged by us at no cost. For rituals at your home, "
     "our team will tell you what to keep ready."),
]


def forward(apps, schema_editor):
    SiteSettings = apps.get_model("core", "SiteSettings")
    for s in SiteSettings.objects.all():
        s.prasadam_countries = "India"
        s.prasadam_days_abroad = ""
        if s.prasadam_cost == OLD_COST:
            s.prasadam_cost = ""
        if s.prasadam_note == OLD_NOTE:
            s.prasadam_note = ""
        s.save()
    SectionItem = apps.get_model("core", "SectionItem")
    for slug, layout, title, old, new in ITEMS:
        SectionItem.objects.filter(section__page__slug=slug, section__layout=layout, title=title,
                                   description=old).update(description=new)
    PolicyPage = apps.get_model("core", "PolicyPage")
    for p in PolicyPage.objects.all():
        if "domestic and international Prasadam courier delivery" in (p.content or ""):
            p.content = p.content.replace("domestic and international Prasadam courier delivery",
                                          "Prasadam courier delivery within India")
            p.save()


class Migration(migrations.Migration):
    dependencies = [("core", "0039_prasadam_abroad_text")]
    operations = [migrations.RunPython(forward, migrations.RunPython.noop)]
