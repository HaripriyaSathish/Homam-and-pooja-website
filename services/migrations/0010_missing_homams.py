"""Add the homams from the 'Missing Homams List' brief (Navagraha, Dosha Nivarana, Longevity, Deity homams).

Already on the site, so not added again: Anjaneya (Hanuman), Uma Maheshwara, Vastu, Kalabhairava, Raja Matangi Homam.
Prices follow the other homams (1 / 2 / 3 pandits) – change them in admin if needed.
"""
from decimal import Decimal

from django.db import migrations
from django.utils.text import slugify

PACKAGES = [("1 Pandit", "11500"), ("2 Pandit", "13500"), ("3 Pandit", "15500")]

# name, image, short description, benefits (icon | text), also show in (category slugs)
HOMAMS = [
    # 1. Navagraha homams
    ("Surya Homam", "aditya-hridaya-homam.webp",
     "Homam to Lord Surya for success in government jobs, promotion, leadership and relief from Pitru dosha.",
     ["work | Success in government jobs", "trending_up | Promotion and higher position", "military_tech | Leadership qualities", "spa | Relief from Pitru dosha"], ["pariharam"]),
    ("Chandra Homam", "navagraha.webp",
     "Homam to Lord Chandra for peace of mind, relief from stress and the good health of one's mother.",
     ["self_improvement | Peace of mind", "spa | Relief from stress and worry", "favorite | Good health of the mother"], ["pariharam"]),
    ("Angaraka (Chevvai) Homam", "murugan.webp",
     "Homam to Lord Angaraka (Mars) to remove Chevvai dosha, clear debts and solve land and property problems.",
     ["verified_user | Relief from Chevvai dosha", "payments | Freedom from debts", "landscape | Land and property problems solved"], ["pariharam"]),
    ("Budha Homam", "navagraha.webp",
     "Homam to Lord Budha (Mercury) for education, business growth, good speech and relief from nerve-related ailments.",
     ["school | Success in education", "storefront | Business growth", "record_voice_over | Good speech and communication", "health_and_safety | Relief from nerve-related ailments"], ["pariharam"]),
    ("Guru (Brihaspati) Homam", "dakshinamoorthy-homam.webp",
     "Homam to Lord Guru (Jupiter) to remove marriage delays, for child blessings and financial growth.",
     ["favorite | Marriage delays removed", "child_care | Blessing of children", "trending_up | Financial growth"], ["pariharam"]),
    ("Shukra Homam", "lotus_goddess.webp",
     "Homam to Lord Shukra (Venus) for harmony between husband and wife, success in the arts and a comfortable life.",
     ["family_restroom | Harmony between husband and wife", "palette | Success in arts", "diamond | Comfort and luxury in life"], ["pariharam"]),
    ("Shani Shanthi Homam", "navagraha.webp",
     "Homam to Lord Shani to reduce the effects of Ezharai Shani, Ashtama Shani and Kandaka Shani.",
     ["shield | Relief from Ezharai (Sade Sati) Shani", "verified_user | Relief from Ashtama and Kandaka Shani", "spa | Peace and stability"], ["pariharam"]),
    ("Rahu Homam", "havan_sanctum.webp",
     "Homam to Lord Rahu for relief from Rahu dasa / bhukti dosha, Kala Sarpa dosha and sudden obstacles.",
     ["verified_user | Relief from Rahu dasa / bhukti dosha", "shield | Kala Sarpa dosha relief", "task_alt | Sudden obstacles removed"], ["pariharam"]),
    ("Ketu Homam", "golden_havan_in_the_temple_sanctum.webp",
     "Homam to Lord Ketu for relief from Ketu dasa dosha, spiritual progress and relief from long-standing illness.",
     ["verified_user | Relief from Ketu dasa dosha", "self_improvement | Spiritual progress", "health_and_safety | Relief from long-standing illness"], ["pariharam"]),
    # 2. Pitru & dosha parihara homams
    ("Thila Homam", "mahalaya-paksha-pitru-shanti-daan-2026.webp",
     "Homam with sesame for relief from Pitru dosha, removal of ancestors' curses and their moksha.",
     ["spa | Relief from Pitru dosha", "family_restroom | Ancestors' curses removed", "self_improvement | Moksha for ancestors"], ["pariharam"]),
    ("Sarpa Shanthi (Naga Dosha) Homam", "veerabhadra_text.webp",
     "Homam for relief from Rahu-Ketu, Kala Sarpa dosha and Putra dosha.",
     ["verified_user | Rahu-Ketu dosha relief", "shield | Kala Sarpa dosha relief", "child_care | Putra dosha removed"], ["pariharam"]),
    ("Kala Sarpa Dosha Homam", "havan_sanctum.webp",
     "Homam to remove the effects of Kala Sarpa dosha in the horoscope.",
     ["shield | Kala Sarpa dosha effects removed", "task_alt | Obstacles in life cleared", "spa | Peace and progress"], ["pariharam"]),
    ("Kuja Dosha Nivarana Homam", "murugan-hd.webp",
     "Homam for Chevvai (Kuja) dosha parihara, which causes delays in marriage.",
     ["favorite | Marriage delays removed", "verified_user | Kuja (Chevvai) dosha parihara", "family_restroom | Happy married life"], ["pariharam"]),
    ("Bala Graha Shanthi Homam", "santana-gopala-homam.webp",
     "Homam for children to remove Balarishta dosha and health problems.",
     ["child_care | Protection for children", "health_and_safety | Health problems removed", "verified_user | Balarishta dosha relief"], ["pariharam"]),
    ("Nakshatra Shanthi (Janma Nakshatra) Homam", "astro_clock.webp",
     "Homam to remove birth star doshas such as Moolam, Ayilyam, Kettai and Visakam.",
     ["auto_awesome | Birth star dosha removed", "verified_user | For Moolam, Ayilyam, Kettai, Visakam stars", "spa | Peace and good fortune"], ["pariharam"]),
    ("Kooshmanda Homam", "hindu_homa_ceremony_by_firelight.webp",
     "Homam to remove sins done knowingly or unknowingly, Brahmahatya dosha and curses.",
     ["spa | Sins done knowingly or unknowingly removed", "verified_user | Brahmahatya dosha relief", "shield | Curses removed"], ["pariharam"]),
    # 3. Longevity & milestone homams
    ("Ugra Ratha Shanthi Homam", "golden_temple_fire_ceremony.webp",
     "Homam performed on completing 59 years, as one begins the 60th year.",
     ["elderly | On completing 59 years", "health_and_safety | Good health and long life", "family_restroom | Family blessings"], []),
    ("Shashti Abda Poorthi Homam", "havan_circle.webp",
     "Ayush homam performed on completing 60 years of age.",
     ["celebration | 60th birthday celebration", "elderly | Long life (Ayush)", "family_restroom | Blessings for the couple and family"], []),
    ("Bhimaratha Shanthi Homam", "golden_temple_havan_ritual.webp",
     "Homam for health and long life, performed at the age of 70.",
     ["elderly | Performed at the age of 70", "health_and_safety | Good health", "spa | Long life"], []),
    ("Sathabhishekam Homam", "temple_fire_ritual_in_golden_light.webp",
     "Special Ayush homam performed on completing 80 years of age.",
     ["celebration | 80th birthday celebration", "elderly | Long life (Ayush)", "family_restroom | Blessings for the whole family"], []),
    # 4. Deity specific homams
    ("Sharabeshwara Homam", "veerabhadra.webp",
     "Homam to Lord Sharabeshwara to remove trouble from enemies, black magic, lasting fear and evil eye.",
     ["shield | Protection from enemies", "block | Black magic removed", "visibility | Evil eye (drishti) removed", "self_improvement | Freedom from fear"], ["special-homam"]),
    ("Hayagriva Homam", "generated_image_3_14.webp",
     "Homam to Lord Hayagriva for higher education, success in competitive exams and better memory.",
     ["school | Success in higher education", "emoji_events | Success in competitive exams", "psychology | Better memory power"], ["special-homam"]),
    ("Sri Sukta Homam", "golden_lakshmi_temple_banner.webp",
     "Homam for the full grace of Goddess Mahalakshmi, business growth and wealth.",
     ["auto_awesome | Grace of Goddess Mahalakshmi", "storefront | Business growth", "payments | Increase in wealth"], ["special-homam"]),
    ("Gayatri Homam", "vedic_scriptures_and_brass_deepam_ceremony.webp",
     "Homam for purity of mind, growth of knowledge, removal of sins and spiritual strength.",
     ["self_improvement | Purity of mind", "psychology | Growth of knowledge", "spa | Removal of sins and spiritual strength"], ["special-homam"]),
    ("Ayyappa (Maha Sastha) Homam", "priest_offering.webp",
     "Homam to Lord Ayyappa for relief from Shani dosha, family harmony and protection.",
     ["verified_user | Relief from Shani dosha", "family_restroom | Family harmony", "shield | Protection"], ["special-homam"]),
    ("Putra Kameshti Homam", "santana-gopala-homam.webp",
     "Homam for couples who have long waited for the blessing of a child.",
     ["child_care | Blessing of a child", "family_restroom | Happiness for the couple", "spa | Removal of Putra dosha"], ["special-homam"]),
    ("Kanakadhara Homam", "radiant_lotus_goddess_in_temple_splendor.webp",
     "Homam to solve long-standing debt problems and increase income.",
     ["payments | Debt problems solved", "trending_up | Increase in income", "auto_awesome | Grace of Goddess Lakshmi"], ["special-homam"]),
    ("Maha Rudra (Ati Rudra) Homam", "rudra_homam.webp",
     "Grand Rudra homam performed to ward off great dangers, long-standing illness and for the welfare of the world.",
     ["shield | Protection from great dangers", "health_and_safety | Relief from long-standing illness", "public | For the welfare of the world"], ["special-homam"]),
    ("Surya Narayana Homam", "aditya-hridaya-homam.webp",
     "Homam to Lord Surya Narayana for relief from eye and heart ailments and better health.",
     ["visibility | Relief from eye ailments", "favorite | Relief from heart ailments", "health_and_safety | Better health"], ["special-homam"]),
    ("Vancha Kalpalatha Ganapathi Homam", "ganesha_glow.webp",
     "Homam to Lord Ganapathi so that what you wish for is fulfilled quickly without obstacles.",
     ["task_alt | Wishes fulfilled quickly", "block | Obstacles removed", "auto_awesome | Blessings of Lord Ganapathi"], ["special-homam"]),
]

# Poojas that should also be listed under Homam (brief: cross-listing)
CROSS_LIST = ["Satyanarayana Pooja", "Dhathri Havana Pooja"]


def add(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    Package = apps.get_model("services", "ServicePackage")
    Category = apps.get_model("services", "ServiceCategory")
    homam = Category.objects.filter(slug="homam").first()
    order = 400
    for name, image, short, benefits, also in HOMAMS:
        order += 1
        if Service.objects.filter(name__iexact=name).exists():
            continue
        base = slugify(name)[:200]
        slug, n = base, 2
        while Service.objects.filter(slug=slug).exists():
            slug, n = f"{base}-{n}", n + 1
        s = Service.objects.create(
            name=name, slug=slug, category=homam, image=f"services/{image}",
            short_description=short,
            description=short + " Performed by our experienced Vedic priests with the sankalpam done in your "
                                "family's name, gotram and nakshatram – in person or joined live on video.",
            benefits="\n".join(benefits),
            price=Decimal(PACKAGES[0][1]), max_price=Decimal(PACKAGES[-1][1]),
            online_enabled=True, offline_enabled=True, mode="both",
            order=order, is_active=True, show_on_services=True,
        )
        for i, (pname, price) in enumerate(PACKAGES, 1):
            Package.objects.create(service=s, name=pname, price=Decimal(price), order=i, is_active=True)
        extra = list(Category.objects.filter(slug__in=also))
        if extra:
            s.also_categories.add(*extra)
    if homam:
        for s in Service.objects.filter(name__in=CROSS_LIST):
            s.also_categories.add(homam)


class Migration(migrations.Migration):
    dependencies = [("services", "0009_mode_switches")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
