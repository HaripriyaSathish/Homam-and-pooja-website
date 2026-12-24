"""One brand name on Home, About Us and the footer: “Homam & Pooja Services” (as in the logo, the address and the Google
listing). “Shastrigal” stays where it means the priests, and in the page titles for Google.
Only the original wording is replaced – anything rewritten in admin stays as it is."""
from django.db import migrations

BRAND = "Homam & Pooja Services"
TEXTS = [
    ("S.N. Homam & Pooja Services", BRAND),
    ("Shastrigal is a dedicated team", f"{BRAND} is a dedicated team"),
    ("Shastrigal is built for families", f"{BRAND} is built for families"),
    ("Shastrigal connects families", f"{BRAND} connects families"),
    ("book an online pooja with Shastrigal?", f"book an online pooja with {BRAND}?"),
    ("Shastrigal arranges online Homam", f"{BRAND} arranges online Homam"),
    ("You can contact Shastrigal to arrange", f"You can contact {BRAND} to arrange"),
    ("does Shastrigal offer?", f"does {BRAND} offer?"),
    ("Shastrigal offers Sri Lakshmi", f"{BRAND} offers Sri Lakshmi"),
    ("Homam services at Shastrigal start", f"Homam services at {BRAND} start"),
]


def replace(obj, fields):
    changed = []
    for field in fields:
        old = getattr(obj, field) or ""
        new = old
        for a, b in TEXTS:
            new = new.replace(a, b)
        if new != old:
            setattr(obj, field, new)
            changed.append(field)
    if changed:
        obj.save(update_fields=changed)


def forwards(apps, schema_editor):
    get = lambda name: apps.get_model("core", name).objects
    pages = ["home", "about"]
    for s in get("Section").filter(page__slug__in=pages):
        replace(s, ["description"])
    for i in get("SectionItem").filter(section__page__slug__in=pages):
        replace(i, ["title", "description"])
    for p in get("Page").filter(slug="about"):
        if p.banner_title == "S.N. Homam &":
            p.banner_title = "Homam &"
            p.save(update_fields=["banner_title"])
        replace(p, ["banner_subtitle"])
        if p.banner_tag == "ABOUT SHASTRIGAL":
            p.banner_tag = "ABOUT US"
            p.save(update_fields=["banner_tag"])
    for site in get("SiteSettings").all():
        site.copyright_text = (site.copyright_text or "").replace("© 2026 Shastrigal.", f"© 2026 {BRAND}.")
        if site.word_social == "Shastrigal on":
            site.word_social = f"{BRAND} on"
        site.save(update_fields=["copyright_text", "word_social"])


class Migration(migrations.Migration):

    dependencies = [("core", "0085_map_full_address")]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
