"""Kumbabhishekam category had no active services although its page lists the types.
Add each type (and Prana Pradishtai) as a bookable service, using the page's own text and pictures."""
from django.db import migrations

TYPES = [
    # name, slug, picture, section item title (for its description)
    ("Aavarthana Kumbabhishekam", "aavarthana-kumbabhishekam", "sections/items/pexels_type1.webp", "1. Aavarthana Kumbabhishekam"),
    ("Anavarthana Kumbabhishekam", "anavarthana-kumbabhishekam", "sections/items/pexels_type2.webp", "2. Anavarthana Kumbabhishekam"),
    ("Punaravarthana Kumbabhishekam", "punaravarthana-kumbabhishekam", "sections/items/pexels_type3.webp", "3. Punaravarthana Kumbabhishekam"),
    ("Antharitha Kumbabhishekam", "antharitha-kumbabhishekam", "sections/items/pexels_type4.webp", "4. Antharitha Kumbabhishekam"),
    ("Prana Pradishtai", "prana-pradishtai", "sections/k5.webp", None),
]
PACKAGES = [("Basic", 51000, 1), ("Standard", 101000, 2), ("Grand", 151000, 3)]


def add(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    ServiceCategory = apps.get_model("services", "ServiceCategory")
    ServicePackage = apps.get_model("services", "ServicePackage")
    SectionItem = None
    try:
        SectionItem = apps.get_model("core", "SectionItem")
    except LookupError:
        pass
    Section = apps.get_model("core", "Section")

    cat = ServiceCategory.objects.filter(slug="kumbabhishekam").first()
    if not cat:
        return
    template = Service.objects.filter(slug="temple-kumbabhishekam").first()
    prana = Section.objects.filter(page__slug="kumbabhishekam", heading__icontains="Prana").first()

    for i, (name, slug, image, item_title) in enumerate(TYPES):
        if Service.objects.filter(slug=slug).exists():
            continue
        desc = ""
        if item_title and SectionItem:
            item = SectionItem.objects.filter(title=item_title).first()
            desc = item.description if item else ""
        elif prana:
            desc = prana.description
        short = (desc.split(". ")[0].rstrip(".") + ".") if desc else f"{name} performed by experienced Shastrigal."
        s = Service.objects.create(
            name=name, slug=slug, category=cat, image=image,
            short_description=short[:250], description=desc or short,
            benefits=template.benefits if template else "",
            includes=template.includes if template else "",
            price=51000, max_price=151000,
            online_enabled=False, offline_enabled=True, mode="offline",
            duration=template.duration if template else "",
            location_label=template.location_label if template else "",
            package_label=template.package_label if template else "Number Of Pandits",
            show_on_services=True, is_active=True, order=1260 + i + 1,
            meta_title=f"{name} | Temple Consecration by Shastrigal",
            meta_description=short[:155],
            meta_keywords=f"{name.lower()}, kumbabhishekam, temple consecration, shastrigal",
        )
        for pname, price, order in PACKAGES:
            ServicePackage.objects.create(service=s, name=pname, price=price, order=order)


def remove(apps, schema_editor):
    apps.get_model("services", "Service").objects.filter(slug__in=[t[1] for t in TYPES]).delete()


class Migration(migrations.Migration):
    dependencies = [("services", "0016_deity_images"), ("core", "0013_more_countries")]
    operations = [migrations.RunPython(add, remove)]
