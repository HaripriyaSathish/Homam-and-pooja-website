"""Ceremonies category shows three services: Griha Pravesam (already there), the Naming ceremony
(new, with the Birth & Child picture from the Ceremonies page) and the Wedding service
(switched back on, named and pictured as on the Ceremonies page)."""
from django.db import migrations
from django.utils.text import slugify

CHILD, WEDDING = "sections/pexels_child.webp", "sections/pexels_wedding.webp"

GROUPS = [
    ("Birth & Child Ceremonies", CHILD,
     "Welcoming a new life is a sacred moment. Traditional rituals performed by experienced Shastrigal bless the child with health, intelligence and prosperity.",
     ["Naming ceremony (Namakaranam pooja)"]),
]
WEDDING_NAME = "Hindu Wedding (Vivaha Homam)"
PACKAGES = [("Basic", 15000, 1), ("Standard", 20000, 2), ("Grand", 25000, 3)]


def _slug(name):
    return "ceremony-" + slugify(name)[:80]


def add(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    ServiceCategory = apps.get_model("services", "ServiceCategory")
    ServicePackage = apps.get_model("services", "ServicePackage")
    cat = ServiceCategory.objects.filter(slug="ceremonies").first()
    if not cat:
        return
    Service.objects.filter(slug="vivaham-wedding-ceremony").update(
        is_active=True, name=WEDDING_NAME, image=WEDDING, order=92)

    template = Service.objects.filter(slug="griha-pravesam").first()
    order = 91
    for heading, image, intro, names in GROUPS:
        for name in names:
            order += 1
            slug = _slug(name)
            if Service.objects.filter(slug=slug).exists():
                continue
            short = f"{name}, one of our {heading.lower()}, performed by experienced Shastrigal."
            s = Service.objects.create(
                name=name, slug=slug, category=cat, image=image,
                short_description=short[:250], description=f"{intro}\n\n{short}",
                benefits=template.benefits if template else "",
                includes=template.includes if template else "",
                price=15000, max_price=25000,
                online_enabled=False, offline_enabled=True, mode="offline",
                duration=template.duration if template else "",
                location_label=template.location_label if template else "",
                package_label=template.package_label if template else "Number Of Pandits",
                show_on_services=True, is_active=True, order=order,
                meta_title=f"{name} | {heading} by Shastrigal"[:200],
                meta_description=short[:155],
                meta_keywords=f"{name.lower()}, {heading.lower()}, hindu ceremony, shastrigal",
            )
            for pname, price, porder in PACKAGES:
                ServicePackage.objects.create(service=s, name=pname, price=price, order=porder)


def remove(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    Service.objects.filter(slug__in=[_slug(n) for g in GROUPS for n in g[3]]).delete()
    Service.objects.filter(slug="vivaham-wedding-ceremony").update(
        is_active=False, name="Vivaham (Wedding) Ceremony", image="services/havan_circle.webp", order=1160)


class Migration(migrations.Migration):
    dependencies = [("services", "0017_kumbabhishekam_types")]
    operations = [migrations.RunPython(add, remove)]
