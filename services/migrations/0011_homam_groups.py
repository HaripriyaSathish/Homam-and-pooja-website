"""The 4 homam groups from the 'Missing Homams List' brief, holding all 35 homams of the list.

New homams (0010) get their group as main category and stay under Homam too.
Homams that were already on the site keep their category and are also shown in their group.
Every listed homam gets SEO title, description and keywords (only where empty).
"""
from django.db import migrations

GROUPS = [
    # slug, name, icon, description, homams (site name, PDF name / other names for SEO)
    ("navagraha-homams", "Navagraha Homams", "brightness_7",
     "Individual Navagraha Shanthi homams for each of the nine planets.", [
         ("Surya Homam", "Surya Homam, Surya Bhagavan Homam, Sun Homam"),
         ("Chandra Homam", "Chandra Homam, Chandra Bhagavan Homam, Moon Homam"),
         ("Angaraka (Chevvai) Homam", "Angaraka Homam, Chevvai Homam, Mangal Homam, Mars Homam"),
         ("Budha Homam", "Budha Homam, Budhan Homam, Mercury Homam"),
         ("Guru (Brihaspati) Homam", "Guru Homam, Brihaspati Homam, Jupiter Homam"),
         ("Shukra Homam", "Shukra Homam, Sukran Homam, Venus Homam"),
         ("Shani Shanthi Homam", "Shani Homam, Shani Shanthi Homam, Saturn Homam, Ezharai Shani parihara"),
         ("Rahu Homam", "Rahu Homam, Rahu Bhagavan Homam, Rahu dosha parihara"),
         ("Ketu Homam", "Ketu Homam, Kethu Homam, Ketu dosha parihara"),
         ("Navagraha homam", "Navagraha Homam, Navagraha Shanthi Homam"),
     ]),
    ("dosha-nivarana-homams", "Dosha Nivarana Homams", "verified",
     "Pitru and dosha parihara homams to remove doshas in the horoscope.", [
         ("Thila Homam", "Thila Homam, Tila Homam, Pitru dosha homam"),
         ("Sarpa Shanthi (Naga Dosha) Homam", "Sarpa Shanthi Homam, Naga Dosha Homam, Sarpa dosha parihara"),
         ("Kala Sarpa Dosha Homam", "Kala Sarpa Dosha Homam, Kalasarpa dosha parihara"),
         ("Kuja Dosha Nivarana Homam", "Kuja Dosha Nivarana Homam, Chevvai dosha homam, Mangal dosha homam"),
         ("Bala Graha Shanthi Homam", "Bala Graha Shanthi Homam, Balarishta dosha homam"),
         ("Nakshatra Shanthi (Janma Nakshatra) Homam", "Nakshatra Shanthi Homam, Janma Nakshatra Homam, Moola nakshatra shanthi"),
         ("Kooshmanda Homam", "Kooshmanda Homam, Kushmanda Homam, Brahmahatya dosha homam"),
     ]),
    ("longevity-shanthi-homams", "Longevity / Shanthi Homams", "celebration",
     "Ayush and milestone birthday homams – 60th, 70th and 80th year shanthi.", [
         ("Ugra Ratha Shanthi Homam", "Ugra Ratha Shanthi Homam, Ugraratha Shanthi, 59th birthday homam"),
         ("Shashti Abda Poorthi Homam", "Shashti Abda Poorthi Homam, Shashtiapthapoorthi, 60th birthday homam"),
         ("Bhimaratha Shanthi Homam", "Bhimaratha Shanthi Homam, Bheemaratha Shanthi, 70th birthday homam"),
         ("Sathabhishekam Homam", "Sathabhishekam Homam, Sadabhishekam, 80th birthday homam"),
     ]),
    ("deity-specific-homams", "Deity Specific Homams", "temple_hindu",
     "Homams to a particular deity for a particular blessing.", [
         ("Sharabeshwara Homam", "Sharabha Homam, Sharabeshwara Homam"),
         ("Anjaneya Homam", "Hanuman Homam, Panchamukha Hanuman Homam, Anjaneya Homam"),
         ("Hayagriva Homam", "Hayagriva Homam, Hayagreeva Homam"),
         ("Sri Sukta Homam", "Sri Sukta Homam, Sri Suktam Homam"),
         ("Gayatri Homam", "Gayatri Homam, Gayathri Homam"),
         ("Ayyappa (Maha Sastha) Homam", "Ayyappa Homam, Maha Sastha Homam, Dharma Sastha Homam"),
         ("Uma Maheshwara Homam", "Uma Maheshwara Homam"),
         ("Putra Kameshti Homam", "Putra Kameshti Homam, Putrakameshti Homam, child blessing homam"),
         ("Vastu Homam", "Vastu Shanthi Homam, Vastu Homam, Vastu dosha homam"),
         ("Kanakadhara Homam", "Kanakadhara Homam, Kanakadhara Lakshmi Homam"),
         ("Maha Rudra (Ati Rudra) Homam", "Ati Rudra Homam, Maha Rudra Homam, Rudra Homam"),
         ("Kalabhairava Homam", "Kala Bhairava Homam, Ashtabhairava Homam, Kalabhairava Homam"),
         ("Surya Narayana Homam", "Surya Narayana Homam, Suryanarayana Homam"),
         ("Raja Matangi Homam", "Raja Matangi Homam, Rajamatangi Homam"),
         ("Vancha Kalpalatha Ganapathi Homam", "Vancha Kalpalatha Ganapathi Homam, Vanchakalpalatha Ganapathy Homam"),
     ]),
]

NEW_FROM_0010_ORDER_ABOVE = 400   # homams added by 0010 have order > 400


def add(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    Category = apps.get_model("services", "ServiceCategory")
    homam = Category.objects.filter(slug="homam").first()
    for i, (slug, name, icon, desc, homams) in enumerate(GROUPS):
        group, _ = Category.objects.get_or_create(slug=slug, defaults={
            "name": name, "icon": icon, "description": desc, "show_in_menu": True,
            "order": 20 + i, "menu_order": 20 + i, "is_active": True})
        for site_name, keywords in homams:
            s = Service.objects.filter(name__iexact=site_name).first()
            if s is None:
                raise RuntimeError(f"Homam not found: {site_name}")
            if s.order > NEW_FROM_0010_ORDER_ABOVE:
                s.category = group            # new homam: its group is the main category
                if homam:
                    s.also_categories.add(homam)
            else:
                s.also_categories.add(group)  # existing homam: keep its category, also show in the group
            if not s.meta_title:
                s.meta_title = f"{s.name} – Book Online or In Person | {name}"[:200]
            if not s.meta_description:
                s.meta_description = (s.short_description or s.name)[:300]
            if not s.meta_keywords:
                s.meta_keywords = f"{keywords}, {name}, homam booking, online homam"[:500]
            s.save()


class Migration(migrations.Migration):
    dependencies = [("services", "0010_missing_homams")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
