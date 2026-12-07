"""Place the new homams beside related homams (not at the end), and the 4 homam groups right under Monthly Homam.

All service positions are multiplied by 10 first (same order as before), which leaves room in between.
"""
from django.db import migrations

# new homam -> the existing service it should follow
AFTER = [
    # Navagraha group, after Navagraha Homam
    ("Surya Homam", "Navagraha homam"), ("Chandra Homam", "Navagraha homam"),
    ("Angaraka (Chevvai) Homam", "Navagraha homam"), ("Budha Homam", "Navagraha homam"),
    ("Guru (Brihaspati) Homam", "Navagraha homam"), ("Shukra Homam", "Navagraha homam"),
    ("Shani Shanthi Homam", "Navagraha homam"), ("Rahu Homam", "Navagraha homam"), ("Ketu Homam", "Navagraha homam"),
    # Dosha group, after the Pitru homam
    ("Thila Homam", "Mahalaya Paksha Pitru Shanti Daan 2026"),
    ("Sarpa Shanthi (Naga Dosha) Homam", "Mahalaya Paksha Pitru Shanti Daan 2026"),
    ("Kala Sarpa Dosha Homam", "Mahalaya Paksha Pitru Shanti Daan 2026"),
    ("Kuja Dosha Nivarana Homam", "Mahalaya Paksha Pitru Shanti Daan 2026"),
    ("Bala Graha Shanthi Homam", "Mahalaya Paksha Pitru Shanti Daan 2026"),
    ("Nakshatra Shanthi (Janma Nakshatra) Homam", "Mahalaya Paksha Pitru Shanti Daan 2026"),
    ("Kooshmanda Homam", "Mahalaya Paksha Pitru Shanti Daan 2026"),
    # Longevity group, after Ayush Homam
    ("Ugra Ratha Shanthi Homam", "Ayush Homam"), ("Shashti Abda Poorthi Homam", "Ayush Homam"),
    ("Bhimaratha Shanthi Homam", "Ayush Homam"), ("Sathabhishekam Homam", "Ayush Homam"),
    # Deity homams, each beside its related homam
    ("Sri Sukta Homam", "Mahalakshmi Homam"),
    ("Kanakadhara Homam", "Lakshmi Homam"),
    ("Vancha Kalpalatha Ganapathi Homam", "Karya Siddhi Ganapathy Homam"),
    ("Maha Rudra (Ati Rudra) Homam", "Rudra Homam"),
    ("Putra Kameshti Homam", "Santana Gopala Homam"),
    ("Hayagriva Homam", "Saraswathi Homam"),
    ("Gayatri Homam", "Aditya Hridaya Homam"), ("Surya Narayana Homam", "Aditya Hridaya Homam"),
    ("Ayyappa (Maha Sastha) Homam", "Shiva Homam"),
    ("Sharabeshwara Homam", "Pratyangira Devi Homam"),
]

# category slug -> (position in filter list, position in Locations menu); groups follow Monthly Homam
CATEGORY_ORDER = {
    "homam": (1, 1), "special-homam": (2, 3), "monthly-homam": (3, 5),
    "navagraha-homams": (4, 6), "dosha-nivarana-homams": (5, 7),
    "longevity-shanthi-homams": (6, 8), "deity-specific-homams": (7, 9),
    "ceremonies": (8, 11), "pariharam": (9, 13), "poojas": (10, 2), "japam": (11, 4),
    "astrology-solutions": (12, 10), "kumbabhishekam": (13, 12),
}


def place(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    Category = apps.get_model("services", "ServiceCategory")
    new_names = {n for n, _ in AFTER}
    for s in Service.objects.exclude(name__in=new_names):
        s.order = s.order * 10
        s.save(update_fields=["order"])
    count = {}
    for name, after in AFTER:
        anchor = Service.objects.filter(name=after).first()
        s = Service.objects.filter(name=name).first()
        if not s:
            continue
        if anchor:
            count[after] = count.get(after, 0) + 1
            s.order = anchor.order + count[after]
            s.save(update_fields=["order"])
    for slug, (order, menu_order) in CATEGORY_ORDER.items():
        Category.objects.filter(slug=slug).update(order=order, menu_order=menu_order)


class Migration(migrations.Migration):
    dependencies = [("services", "0011_homam_groups")]
    operations = [migrations.RunPython(place, migrations.RunPython.noop)]
