"""Client price & content update (December 2026).

* Homams: 1 / 3 / 5 Pandits – ₹11,501 / ₹15,499 / ₹18,499, Pooja Samagri & Pandit Dakshina included.
* Varahi & Pratyangira Devi Homams: 2 / 4 / 5 Pandits – ₹15,501 / ₹23,499 / ₹29,499.
* Chandi Homam → “Chandi Homam – Chandi Japam” (Nava Chandi 9 Pandits, Dasha Chandi 10 Pandits):
  Basic ₹65,000, Medium ₹77,800, Full ₹1,11,111.
* All Japams: the mantra-count (“Chants”) options are removed → 2 / 4 / 6 Pandits – ₹11,501 / ₹15,499 / ₹19,499.
* Griha Pravesam: 2 Pandits ₹15,800 (selected Pooja items only), 4 Pandits ₹24,600.
* Wedding and every Kumbabhishekam service: “On-Call Cost” (contact for pricing).
* Monthly Homam: Pradosham, Sankatahara Chaturthi, Pournami (Full Moon) and Amavasya (New Moon).
* 48-day event package: ₹36,500.
* Namakaranam is approved as it is – not touched.
"""
from decimal import Decimal

from django.db import migrations
from django.db.models import Q

INCLUDED = "Pooja items (Pooja Samagri) and Pandit Dakshina are included in all packages."
INCLUDED_SENTENCE = ("All our packages include the Pooja items (Pooja Samagri) and the Pandit Dakshina – "
                     "there is nothing extra to buy or pay to the priests.")
JAPAM_NOTE = "The cost may vary depending on the number (count) of mantras chanted."

HOMAM_CATEGORIES = ["homam", "special-homam", "navagraha-homams", "dosha-nivarana-homams",
                    "longevity-shanthi-homams", "deity-specific-homams", "monthly-homam"]
HOMAM_PACKAGES = [("1 Pandit", 11501), ("3 Pandits", 15499), ("5 Pandits", 18499)]

VARAHI_PRATYANGIRA = ["varahi-homam", "maha-varahi-homam", "pratyangira-devi-homam"]
VARAHI_PACKAGES = [("2 Pandits", 15501), ("4 Pandits", 23499), ("5 Pandits", 29499)]

JAPAM_PACKAGES = [("2 Pandits", 11501), ("4 Pandits", 15499), ("6 Pandits", 19499)]

CHANDI_SLUGS = ["chandi-homam", "chandi-japam"]
CHANDI_PACKAGES = [("Basic Package", 65000), ("Medium Package", 77800), ("Full Package", 111111)]
CHANDI_NAME = "Chandi Homam – Chandi Japam"
CHANDI_SHORT = ("Chandi Homam with Chandi Japam (Durga Saptashati parayanam) – available as Nava Chandi "
                "with 9 Pandits and Dasha Chandi with 10 Pandits.")
CHANDI_DESC = """Chandi Homam – Chandi Japam is one of the most powerful worships of Goddess Chandi (Durga). The 700 verses of the Devi Mahatmyam (Durga Saptashati) are chanted as Chandi Japam and then offered into the sacred fire as Chandi Homam, removing negativity, evil eye, black magic and long-standing obstacles.

Nava Chandi – performed with 9 Pandits, who chant the Chandi Japam together and complete the homam with poornahuti. Recommended for protection, victory over difficulties and the well-being of the family.

Dasha Chandi – performed with 10 Pandits for a grander, more elaborate homam with additional parayanam rounds. Recommended for major life problems, business growth and strong spiritual protection.

Who should perform it? Anyone who faces repeated obstacles, ill health, enemies, legal problems or the effects of black magic, and devotees who seek the blessings of Goddess Durga for courage, success and prosperity.

""" + INCLUDED_SENTENCE + """ Please call us to choose between Nava Chandi and Dasha Chandi and the package that suits you."""

GRIHA_PACKAGES = [("2 Pandits", 15800, "Includes only selected Pooja items"), ("4 Pandits", 24600, "")]

WEDDING_SHORT = "Traditional Hindu wedding (Vivaham) with Vedic homam, performed by experienced Shastrigal – cost on call."
WEDDING_DESC = """A Hindu wedding (Vivaham) is a sacred samskara that unites two families with the blessings of Agni, the Devas and the elders. Our experienced Shastrigal conduct every ritual according to your family tradition – Tamil Iyer, Iyengar, Telugu, Kannada, Malayalam or North Indian.

The ceremony includes Vratham and Nandi, Kasi Yatra, Maalai Maatral, Oonjal, Kanyadanam, Mangalya Dharanam, Paanigrahanam, Saptapadi, the Vivaha Homam and Ashirvadam. Every step is explained to the families so that everyone can take part with understanding.

Because every wedding is different – the rituals your family follows, the number of days, the number of Pandits, the venue and the Pooja items needed – the cost is shared on call. Call or WhatsApp us with your date and venue and our team will plan the ceremony and give you the exact cost.

We perform weddings in India and for families in the USA, UK, Canada, Australia, Singapore, Malaysia and the UAE, in person or with Shastrigal travelling to your venue."""

MONTHLY = [
    # slug, name, short, description, picture copied from this service
    ("monthly-pradosham-rudra-homam", "Monthly Pradosham Rudra Homam",
     "Rudra Homam on every Pradosham for the blessings of Lord Shiva.",
     "Pradosham, the twilight time on the 13th lunar day (Trayodashi), is the most auspicious time to worship Lord Shiva and Nandi. "
     "Every month our Shastrigal perform Rudra Homam and Abhishekam on Pradosham in your name, for relief from sins, "
     "good health, peace of mind and the removal of obstacles.", None),
    ("monthly-sankatahara-ganapathi-homam", "Monthly Sankatahara Chaturthi Ganapathi Homam",
     "Ganapathi Homam on every Sankatahara Chaturthi for removal of obstacles.",
     "Sankatahara Chaturthi, the fourth day after the full moon, is dedicated to Lord Ganesha – the remover of troubles (sankata). "
     "Every month our Shastrigal perform Ganapathi Homam on Sankatahara Chaturthi in your name, so that obstacles are removed "
     "and new beginnings in work, studies and family life are blessed.", None),
    ("monthly-pournami-homam", "Monthly Pournami (Full Moon) Homam",
     "Homam on every Pournami (Full Moon) for prosperity and the blessings of the Divine Mother.",
     "Pournami, the full moon day, is filled with divine energy and is ideal for worshipping the Divine Mother, Lord Satyanarayana "
     "and Lalitha Tripura Sundari. Every month our Shastrigal perform the Pournami homam in your name for prosperity, "
     "harmony in the family and fulfilment of wishes.", "lalitha-homam"),
    ("monthly-amavasya-homam", "Monthly Amavasya (New Moon) Homam",
     "Homam and Pitru tarpanam on every Amavasya (New Moon) for the peace of ancestors.",
     "Amavasya, the new moon day, is the most important day to honour our ancestors (Pitrus). Every month our Shastrigal perform "
     "the Amavasya homam with Pitru tarpanam in your name, bringing peace to the ancestors, removing Pitru dosha and "
     "blessing the family with harmony and progress.", "mahalaya-paksha-pitru-shanti-daan-2026"),
]
MONTHLY_CATEGORY_TEXT = ("Homams performed every month on auspicious days – Pradosham, Sankatahara Chaturthi, "
                         "Pournami (Full Moon) and Amavasya (New Moon). Pooja Samagri and Pandit Dakshina included.")

EVENT_48_SLUG = "mandala-pooja-48-days-online"
EVENT_48_PRICE = 36500


def _set_packages(ServicePackage, service, packages, label=None):
    """Replace the service's options with the new ones (bookings keep their own copy of name and price)."""
    service.packages.all().delete()
    for i, pkg in enumerate(packages, 1):
        name, price = pkg[0], pkg[1]
        desc = pkg[2] if len(pkg) > 2 else ""
        ServicePackage.objects.create(service=service, name=name, price=Decimal(price), description=desc, order=i)
    prices = [p[1] for p in packages]
    service.price = Decimal(min(prices))
    service.max_price = Decimal(max(prices)) if max(prices) > min(prices) else None
    if label:
        service.package_label = label


def _add_sentence(text, sentence):
    text = (text or "").strip()
    if sentence in text:
        return text
    return f"{text}\n\n{sentence}" if text else sentence


def _includes(service, *lines):
    have = [l.strip() for l in (service.includes or "").splitlines() if l.strip()]
    have = [l for l in have if l.lower() not in ("all pooja samagri and homam materials",)]
    for line in lines:
        if line not in have:
            have.insert(0, line)
    service.includes = "\n".join(have)


def forwards(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    ServiceCategory = apps.get_model("services", "ServiceCategory")
    ServicePackage = apps.get_model("services", "ServicePackage")

    special = set(VARAHI_PRATYANGIRA + CHANDI_SLUGS)

    # ---- Monthly Homam: Pradosham, Sankatahara Chaturthi, Pournami, Amavasya
    monthly = ServiceCategory.objects.filter(slug="monthly-homam").first()
    if monthly:
        monthly.description = MONTHLY_CATEGORY_TEXT
        monthly.is_active = True
        monthly.save()
        base = Service.objects.filter(slug="monthly-sankatahara-ganapathi-homam").first()
        for i, (slug, name, short, desc, picture_from) in enumerate(MONTHLY, 1):
            s = Service.objects.filter(slug=slug).first()
            if s is None:
                if base is None:
                    continue
                pic = Service.objects.filter(slug=picture_from).first() if picture_from else None
                s = Service(slug=slug, category=monthly, image=(pic or base).image.name,
                            benefits=base.benefits, includes=base.includes, duration=base.duration,
                            location_label=base.location_label, online_enabled=True, offline_enabled=True, mode="both",
                            price=Decimal("11501"))
            s.name, s.short_description = name, short
            s.description = desc
            s.is_active = True
            s.order = 40 + i
            s.meta_title = f"{name} | Book Online with Shastrigal"[:200]
            s.meta_description = short[:155]
            s.save()

    # ---- All Homams (every Homam category) – except Varahi, Pratyangira and Chandi (own prices below)
    homams = (Service.objects.filter(name__icontains="homam").exclude(category__slug__in=["ceremonies", "kumbabhishekam"])
              .exclude(slug__in=special).exclude(slug__icontains="sankalpam"))
    for s in homams:
        _set_packages(ServicePackage, s, HOMAM_PACKAGES, label="Number Of Pandits")
        s.price_note = INCLUDED
        s.description = _add_sentence(s.description, INCLUDED_SENTENCE)
        _includes(s, "Pandit Dakshina", "All Pooja items (Pooja Samagri) and homam materials")
        s.save()

    # ---- Varahi Homam & Pratyangira Devi Homam
    for s in Service.objects.filter(slug__in=VARAHI_PRATYANGIRA):
        _set_packages(ServicePackage, s, VARAHI_PACKAGES, label="Number Of Pandits")
        s.price_note = INCLUDED
        s.description = _add_sentence(s.description, INCLUDED_SENTENCE)
        _includes(s, "Pandit Dakshina", "All Pooja items (Pooja Samagri) and homam materials")
        s.save()

    # ---- Chandi Homam – Chandi Japam
    for s in Service.objects.filter(slug__in=CHANDI_SLUGS):
        _set_packages(ServicePackage, s, CHANDI_PACKAGES, label="Choose Your Package")
        if s.slug == "chandi-homam":
            s.name = CHANDI_NAME
            s.meta_title = "Chandi Homam – Chandi Japam | Nava Chandi & Dasha Chandi by Shastrigal"
            s.meta_keywords = ("chandi homam, chandi japam, nava chandi homam, dasha chandi homam, durga saptashati, "
                               "chandi homam usa, chandi homam uk, chandi homam singapore, chandi homam chennai")
        s.short_description = CHANDI_SHORT
        s.description = CHANDI_DESC
        s.meta_description = CHANDI_SHORT[:155]
        s.price_note = INCLUDED
        _includes(s, "Pandit Dakshina", "All Pooja items (Pooja Samagri) and homam materials")
        s.save()

    # ---- All Japams: no more mantra-count (“Chants”) options
    japams = (Service.objects.filter(Q(category__slug="japam") | Q(also_categories__slug="japam"))
              .filter(name__icontains="japam").exclude(slug__in=CHANDI_SLUGS).distinct())
    for s in japams:
        _set_packages(ServicePackage, s, JAPAM_PACKAGES, label="Number Of Pandits")
        s.price_note = JAPAM_NOTE
        s.description = _add_sentence(s.description, JAPAM_NOTE)
        s.save()

    # ---- Griha Pravesam
    g = Service.objects.filter(slug="griha-pravesam").first()
    if g:
        _set_packages(ServicePackage, g, GRIHA_PACKAGES, label="Number Of Pandits")
        g.price_note = "The 2 Pandits package includes only selected Pooja items; the 4 Pandits package is the complete ceremony."
        g.save()

    # ---- Wedding: On-Call Cost, new text
    w = Service.objects.filter(slug="vivaham-wedding-ceremony").first()
    if w:
        w.price_on_call = True
        w.short_description = WEDDING_SHORT
        w.description = WEDDING_DESC
        w.price_note = ""
        w.meta_description = WEDDING_SHORT[:155]
        w.save()

    # ---- Kumbabhishekam: On-Call Cost
    Service.objects.filter(Q(category__slug="kumbabhishekam") | Q(name__icontains="kumbabhishekam")).update(price_on_call=True)

    # ---- 48-day event package
    e = Service.objects.filter(slug=EVENT_48_SLUG).first()
    if e:
        _set_packages(ServicePackage, e, [("48 Days Event Package", EVENT_48_PRICE, "48 days of daily pooja in your name")],
                      label="Package")
        e.price_note = "48-day event package – daily pooja for 48 days, Pooja Samagri & Pandit Dakshina included."
        e.save()

    # ---- Category texts
    for slug in HOMAM_CATEGORIES:
        c = ServiceCategory.objects.filter(slug=slug).first()
        if c and "Dakshina" not in (c.description or ""):
            c.description = _add_sentence(c.description, "Pooja Samagri and Pandit Dakshina included.").replace("\n\n", " ")
            c.save()


class Migration(migrations.Migration):
    dependencies = [("services", "0025_topbar_currency")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
