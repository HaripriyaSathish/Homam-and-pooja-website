"""
Fill the database with the content from the Figma design.
Images are copied from /seed_assets into /media (converted to optimised WebP).

    python manage.py seed_data            # first time
    python manage.py seed_data --reset    # wipe website content and seed again (bookings are kept)
"""
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify
from PIL import Image

from core.models import (City, Country, Event, GalleryImage, HeroSlide, Mantra, Page, Section, SectionItem,
                         SiteSettings, Testimonial, Video)
from services.models import Service, ServiceCategory, ServicePackage

SRC = Path(settings.BASE_DIR) / "seed_assets"

# Friendly aliases for the files that came with the design
IMG = {
    "logo": "homam-and-pooja-service-log-1536.jpeg.bv.webp",
    "chandi_banner": "Chandi Homam_ Radiant Durga Blessing Fire Ritual.png",
    "crimson_banner": "Crimson Gold Mandala Wedding Banner.png",
    # same banner with the mandala + hanging lamps lifted out (they are separate animated layers)
    "crimson_clean": "Crimson Banner Clean.png",
    "devotee_praying": "Devotee Praying Before a Glowing Shrine.png",
    "diya_banner": "Elegant Temple Diya and Floral Banner.webp",
    "ganesha_banner": "Ganesha Temple Elegance Banner.png",
    "astro_clock": "Generated image 1 (82).png",
    "lakshmi_homam": "Generated image 1 (83).png",
    "priest_homam": "Generated image 1 (84).png",
    "shatru_text": "Generated image 1 (85).png",
    "varahi_mantra": "Generated image 1 (87).png",
    "rudra_homam": "Generated image 2 (16).png",
    "priests_group": "Generated image 2 (17).png",
    "astrologer": "Generated image 2 (18).png",
    "lalitha": "Generated image 2 (19).png",
    "hanuman_mantra": "Generated image 2 (20).png",
    "lakshmi_lotus": "Generated image 25 (1).png",
    "scripture_lamp": "Generated image 3 (14).png",
    "priest_prep": "Generated image 3 (15).png",
    "kumbabhishekam": "Generated image 3 (16).png",
    "tripura": "Generated image 3 (17).png",
    "shiva_mantra": "Generated image 3 (18).png",
    "yantra_pooja": "Generated image 4 (12).png",
    "family_homam": "Generated image 4 (13).png",
    "bhairava_text": "Generated image 4 (14).png",
    "subramanya_mantra": "Generated image 4 (15).png",
    "priest_offering": "Generated image 5 (3).png",
    "shatru_label": "Generated image 5 (4).png",
    "ganesha_mantra": "Generated image 5 (5).png",
    "ganesha_pooja": "Generated image 6 (1).png",
    "veerabhadra_text": "Generated image 6 (2).png",
    "zodiac": "Glowing Vedic Zodiac Mandala.png",
    "durga_fire": "Goddess Durga’s Sacred Fire Ritual.png",
    "ganesha_glow": "Golden Ganesha Temple Glow.png",
    "havan_circle": "Golden Havan Ritual Circle with Lotus.png",
    "havan_sanctum": "Golden Havan in the Temple Sanctum.webp",
    "lakshmi_banner": "Golden Lakshmi Temple Banner.png",
    "temple_fire_banner": "Golden Temple Fire Ceremony.png",
    "globe_banner": "Golden Temple Globe and Lotus Banner.png",
    "havan_banner": "Golden Temple Havan Ritual.png",
    "astro_altar": "Golden Vedic Astrology Altar.png",
    "homa_firelight": "Hindu Homa Ceremony by Firelight.png",
    "ganapathi_text": "Maha Ganapathi Homam Devotional Banner.png",
    # slide copies with the printed title removed (the site draws its own text on the red panel)
    "ganapathi_clean": "Maha Ganapathi Banner Clean.png",
    "chandi_clean": "Chandi Homam Banner Clean.png",
    "chandi_art": "Chandi Homam Banner Art.webp",
    "ganapathi_art": "Maha Ganapathi Banner Art.png",
    "maroon_banner": "Maroon Pooja Fire and Golden Mandala Banner.png",
    "events_havan": "Golden Temple Havan Ritual.png",
    "navagraha": "Navagraha Homam_ Sacred Fire and Planets.png",
    "deepam_petals": "Ornate Brass Deepam with Flower Petals.png",
    "deepam_peacock": "Ornate Brass Deepam with Flowers.png",
    "deepam_tall": "Ornate Brass Deepam with Flowers.png",
    "gopuram_cutout": "Ornate Golden Temple Gopuram Cutout.png",
    "gopuram_fragment": "Ornate Golden Temple Gopuram Fragment.png",
    "priests_circle": "Ornate Temple Homam Ceremony Background.png",
    "priests_temple": "Vedic Homam in a Sacred Temple.png",
    "durga_homam": "Radiant Durga Homam in a Temple.png",
    "durga_shrine": "Radiant Durga Temple Shrine.png",
    "lotus_goddess": "Radiant Lotus Goddess in Temple Splendor.png",
    "fire_frame": "Realistic Vedic Fire Ritual in Golden Frame.png",
    "shatru": "Shatru Samhara Homam Ritual Flames.png",
    "durga_lion": "Goddess Durga’s Sacred Fire Ritual.png",
    "bhairava": "Swarna Akarshana Bhairava Homam മണ്ഡലം.png",
    "fire_light_banner": "Temple Fire Ritual in Golden Light.png",
    "sudarshana": "Vedic Fire Ritual with Ornate Mandala.webp",
    "mrityunjaya": "Vedic Homam in a Sacred Temple.png",
    "scriptures_books": "Vedic Scriptures and Brass Deepam Ceremony.png",
    "veerabhadra": "Veerabhadra Amidst Sacred Flames.png",
    "puja_setup": "Vibrant Hindu Puja Ceremony Setup.png",
    "ab1": "ab1.png", "ab2": "ab2.png", "ab3": "ab3.png", "ab4": "ab4.png",
    "k1": "k1.png", "k2": "k2.png", "k3": "k3.png", "k4": "k4.png", "k5": "k5.png", "k6": "k6.png", "k7": "k7.png",
    "shas": "shas-300x169-480.jpeg.bv.webp", "shas1": "shas1-300x225.webp", "shas10": "shas10-300x225-480.jpeg.bv.webp",
    "shas2": "shas2-300x225.webp", "shas3": "shas3-300x225-480.jpeg.bv.webp",
    "murugan": "shatru-samhara-homam-soora-samharam-2026-300x300.webp",
    "temple_prayer": "temple_prayer_white_removed.png",
}


VARAHI_VERSES = """oṁ namō varāhavadanāyai namaḥ |
oṁ namō vārāhyai namaḥ |
oṁ varārūpiṇyai namaḥ |
oṁ krōḍānanāyai namaḥ |
oṁ kōlamukhyai namaḥ |
oṁ jagadambāyai namaḥ |
oṁ taruṇyai namaḥ |
oṁ viśvēśvaryai namaḥ |
oṁ śaṅkhinyai namaḥ |
oṁ cakriṇyai namaḥ |
oṁ khaḍgaśūlagadāhastāyai namaḥ |
oṁ musaladhāriṇyai namaḥ |
oṁ halasakādi samāyuktāyai namaḥ |
oṁ bhaktānāmabhayapradāyai namaḥ |
oṁ iṣṭārthadāyinyai namaḥ |
oṁ ghōrāyai namaḥ |
oṁ mahāghōrāyai namaḥ |"""


class Command(BaseCommand):
    help = "Seed website content (pages, sections, services, images) from the Figma design."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing website content first.")

    # ------------------------------------------------------------------ helpers
    def img(self, key, folder):
        """Copy a design image into media/<folder>/ as optimised WebP and return its storage name."""
        src = SRC / IMG[key]
        name = f"{folder}/{slugify(key)}.webp"
        dest = Path(settings.MEDIA_ROOT) / name
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(src) as im:
                im = im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
                if im.width > 1920:
                    im = im.resize((1920, round(im.height * 1920 / im.width)), Image.LANCZOS)
                im.save(dest, "WEBP", quality=82, method=6)
        return name

    def logo_variants(self):
        """Logo without its white box: one for the cream header, one with light text for the red footer."""
        out = {}
        with Image.open(SRC / IMG["logo"]) as im:
            im = im.convert("RGB")
            px = im.load()
            w, h = im.size
            # the round emblem keeps its white centre (only the outer box goes transparent)
            emb = im.crop((0, 0, int(w * 0.36), h)).point(lambda v: 255 if v < 200 else 0).convert("L").getbbox()
            cx, cy = (emb[0] + emb[2]) / 2, (emb[1] + emb[3]) / 2
            rad2 = (min(emb[2] - emb[0], emb[3] - emb[1]) / 2 - 2) ** 2
            head = Image.new("RGBA", (w, h))
            foot = Image.new("RGBA", (w, h))
            hp, fp = head.load(), foot.load()
            for y in range(h):
                for x in range(w):
                    r, g, b = px[x, y]
                    lo = min(r, g, b)
                    # white -> transparent, with soft edges
                    a = 255 if lo < 200 else max(0, round((255 - lo) * 255 / 55))
                    if (x - cx) ** 2 + (y - cy) ** 2 <= rad2:
                        a = 255
                    if a == 0:
                        continue
                    if a < 255:  # un-blend the white so edges don't glow
                        k = a / 255
                        r, g, b = (max(0, min(255, round((c - 255 * (1 - k)) / k))) for c in (r, g, b))
                    hp[x, y] = (r, g, b, a)
                    sat = max(r, g, b) - lo
                    lum = 0.3 * r + 0.59 * g + 0.11 * b
                    # dark / greyish lettering (outside the round emblem) turns cream on the red footer
                    if x > w * 0.36 and (sat < 60 or (lum < 95 and b >= g)):
                        fp[x, y] = (255, 243, 220, a)
                    else:
                        fp[x, y] = (r, g, b, a)
            for key, img in (("logo", head), ("logo-footer", foot)):
                box = img.getbbox()
                img = img.crop(box)
                if img.width > 900:
                    img = img.resize((900, round(img.height * 900 / img.width)), Image.LANCZOS)
                name = f"site/{key}.webp"
                dest = Path(settings.MEDIA_ROOT) / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                img.save(dest, "WEBP", quality=90, method=6)
                out[key] = name
        return out["logo"], out["logo-footer"]

    def section(self, page, order, layout, label, items=(), **fields):
        for key in ("image", "image_2", "background_image"):
            if fields.get(key):
                fields[key] = self.img(fields[key], "sections")
        sec = Section.objects.create(page=page, order=order, layout=layout, admin_label=label, **fields)
        for i, item in enumerate(items, 1):
            item = dict(item)
            if item.get("image"):
                item["image"] = self.img(item["image"], "sections/items")
            SectionItem.objects.create(section=sec, order=i, **item)
        return sec

    # ------------------------------------------------------------------ main
    @transaction.atomic
    def handle(self, *args, **opts):
        if not SRC.exists():
            self.stderr.write(self.style.ERROR(f"Image folder not found: {SRC}"))
            return
        if Section.objects.exists() and not opts["reset"]:
            self.stdout.write(self.style.WARNING("Content already exists. Run with --reset to replace it."))
            return
        if opts["reset"]:
            for model in (SectionItem, Section, Page, HeroSlide, Testimonial, Video, GalleryImage, Event, Mantra,
                          City, Country, ServicePackage, Service, ServiceCategory):
                model.objects.all().delete()

        self.seed_settings()
        cats = self.seed_categories()
        services = self.seed_services(cats)
        self.seed_pages()
        self.seed_slides()
        self.seed_collections(services)
        self.seed_locations(services)
        self.seed_admin()
        self.stdout.write(self.style.SUCCESS("Seed data created. Admin: /admin  (admin / admin123)"))

    # ------------------------------------------------------------------ settings
    def seed_settings(self):
        s = SiteSettings.load()
        s.site_name = "Homam & Pooja Services"
        s.tagline = "Vedic Wisdom… Divine Blessings…"
        s.logo, _ = self.logo_variants()
        # footer shows the original logo image (with its own white background)
        orig = Path(settings.MEDIA_ROOT) / "site" / "logo-original.webp"
        with Image.open(SRC / IMG["logo"]) as im:
            im.convert("RGB").save(orig, "WEBP", quality=90, method=6)
        s.footer_logo = "site/logo-original.webp"
        s.phone_primary = "+91 8825758721"
        s.phone_secondary = "+91 9841558766"
        s.whatsapp_number = "918825758721"
        s.email = "shastrigal.poojaservice@gmail.com"
        s.address = ("Homam & Pooja Services, Shivalaya No 82 A, Dhenupuri Housing Colony, "
                     "Anjaneyar Kovil Street, Madambakkam, Chennai 600126, Tamil Nadu, India")
        s.map_embed_url = "https://maps.google.com/maps?q=Madambakkam%20Chennai%20600126&t=&z=15&ie=UTF8&iwloc=&output=embed"
        s.directions_url = "https://www.google.com/maps/dir/?api=1&destination=Madambakkam+Chennai+600126"
        s.footer_about = "Authentic Vedic Homam, Pooja and spiritual services performed by experienced priests – online and in person."
        s.copyright_text = "© 2026 Homam & Pooja Services. All Rights Reserved."
        s.footer_credit = "Powered by Devotion & Tradition"
        s.google_rating_label = "EXCELLENT"
        s.google_review_count = 30
        s.booking_notification_email = "shastrigal.poojaservice@gmail.com"
        s.additional_charges = Decimal("0")
        s.meta_description = "Book authentic Vedic Homam and Pooja services online and in person with experienced priests."
        s.save()

    # ------------------------------------------------------------------ services
    def seed_categories(self):
        data = [
            ("Homam", "local_fire_department", "homa_firelight", "Sacred fire rituals for peace, prosperity and well-being."),
            ("Special Homam", "workspace_premium", "tripura", "Powerful homams for specific deities and life goals."),
            ("Monthly Homam", "event_available", "priests_group", "Homams performed every month on auspicious days."),
            ("Ceremonies", "celebration", "priest_offering", "Griha pravesam, weddings and other Vedic ceremonies."),
            ("Pariharam", "self_improvement", "family_homam", "Vedic remedies based on astrological guidance."),
            ("Poojas", "temple_buddhist", "puja_setup", "Traditional poojas performed with devotion."),
            ("Japam", "menu_book", "lalitha", "Mantra japam and parayanam by learned priests."),
            ("Astrology Solutions", "psychology_alt", "astro_altar", "Horoscope consultation and muhurtham guidance."),
            ("Kumbabhishekam", "temple_hindu", "k6", "Temple consecration and abhishekam services."),
        ]
        cats = {}
        for i, (name, icon, image, desc) in enumerate(data, 1):
            cats[name] = ServiceCategory.objects.create(name=name, icon=icon, image=self.img(image, "categories"),
                                                        description=desc, order=i)
        return cats

    def seed_services(self, cats):
        D = ("{name} is performed by our experienced Vedic priests strictly according to the Agama and Vedic "
             "traditions. Every step – sankalpam, kalasa sthapanam, mantra japam, homam and poornahuti – is done "
             "with devotion on your behalf.\n\nYou can take part live through a video call from anywhere in the "
             "world, or invite our priests to perform it in person. Prasadam can be couriered after the ritual.")
        B = "spa | Remove Obstacles\nbalance | Bring Harmony\nsavings | Attract Prosperity\nverified_user | Divine Protection\nself_improvement | Enhance Well-being"
        INC = "Sankalpam with your family details\nAll pooja samagri and homam materials\nExperienced priests\nPrasadam (courier on request)"
        rows = [
            # name, category, image, price, max, mode, featured, short
            ("Maha Ganapathi Homam", "Homam", "ganesha_glow", 11000, 15500, "both", True, "Remove obstacles and bring prosperity with Lord Ganesha's divine blessings."),
            ("Navagraha homam", "Homam", "navagraha", 11000, None, "both", True, "Pacify the nine planets and reduce malefic planetary effects."),
            ("Durga Homam", "Homam", "durga_homam", 11000, None, "both", True, "Invoke Goddess Durga for protection, courage and victory."),
            ("Maha Mrityunjaya Homam", "Homam", "mrityunjaya", 11000, None, "both", True, "For good health, longevity and protection from negative energies."),
            ("Sudarshana Homam", "Homam", "sudarshana", 11000, 15500, "both", False, "Lord Sudarshana's protection against evil eye and black magic."),
            ("Ayush Homam", "Homam", "fire_frame", 11000, None, "both", False, "Performed for long life and good health, especially on birthdays."),
            ("Tripura Sundari Homam", "Special Homam", "lotus_goddess", 11500, 15500, "both", True, "Worship of Goddess Tripura Sundari for grace, beauty and abundance."),
            ("Swarna Akarshana Bhairava Homam", "Special Homam", "bhairava", 11000, 15500, "both", True, "Attract wealth and clear debts through Lord Bhairava's blessings."),
            ("Shatru Samhara Homam", "Special Homam", "durga_lion", 11000, 27000, "both", True, "Lord Subramanya's homam to overcome enemies and obstacles."),
            ("Agora Veerabhadran Homam", "Special Homam", "veerabhadra", 11000, 15500, "both", True, "Fierce protection and removal of fear and negativity."),
            ("Chandi Homam", "Special Homam", "durga_fire", 21000, 35000, "offline", False, "Powerful homam of Goddess Chandi for victory and protection."),
            ("Lakshmi Kubera Homam", "Special Homam", "lotus_goddess", 11000, 15500, "both", False, "Invite wealth, abundance and prosperity into your home."),
            ("Monthly Sankatahara Ganapathi Homam", "Monthly Homam", "priests_group", 11000, None, "online", False, "Monthly homam on Sankatahara Chaturthi for continuous blessings."),
            ("Monthly Pradosham Rudra Homam", "Monthly Homam", "rudra_homam", 11000, None, "online", False, "Lord Shiva's homam on every Pradosham day."),
            ("Griha Pravesam", "Ceremonies", "priest_offering", 15000, 25000, "offline", False, "House-warming ceremony with Ganapathi, Vastu and Navagraha poojas."),
            ("Vivaham (Wedding) Ceremony", "Ceremonies", "havan_circle", 31000, 51000, "offline", False, "Traditional Vedic wedding rituals by experienced priests."),
            ("Rahu Ketu Pariharam", "Pariharam", "havan_sanctum", 11000, None, "both", False, "Remedy pooja to reduce Rahu–Ketu dosha effects."),
            ("Sarpa Dosha Nivarthi Pooja", "Pariharam", "veerabhadra_text", 11000, None, "both", False, "Pooja to relieve sarpa / naga dosha as advised by astrologers."),
            ("Satyanarayana Pooja", "Poojas", "puja_setup", 11000, 15500, "both", True, "Lord Satyanarayana pooja for happiness and fulfilment of wishes."),
            ("Mandala Pooja – 48 Days Online", "Poojas", "murugan", 21000, None, "online", False, "48 days of daily worship for your favourite deity, performed online."),
            ("Varahi Pooja", "Poojas", "durga_shrine", 11000, None, "both", False, "Worship of Goddess Varahi for protection and strength."),
            ("Lalitha Sahasranama Parayanam", "Japam", "lalitha", 11000, None, "online", False, "Chanting of the thousand names of Goddess Lalitha."),
            ("Rudra Japam", "Japam", "priest_prep", 11000, None, "both", False, "Sri Rudram chanting for Lord Shiva's blessings."),
            ("Horoscope Consultation", "Astrology Solutions", "astrologer", 11000, None, "online", False, "Detailed horoscope reading and remedies by our astrologer."),
            ("Muhurtham Fixing", "Astrology Solutions", "astro_clock", 11000, None, "online", False, "Find the most auspicious time for your important events."),
            ("Temple Kumbabhishekam", "Kumbabhishekam", "k6", 51000, 151000, "offline", False, "Complete temple consecration ceremony with yagasalai poojas."),
            ("Abhishekam Seva", "Kumbabhishekam", "k5", 11000, None, "both", False, "Sacred abhishekam to the deity with milk, curd, honey and more."),
        ]
        # Figma services page: 12 products, in this order (the rest stay in admin, hidden)
        SHOWN = ["Tripura Sundari Homam", "Navagraha homam", "Durga Homam", "Swarna Akarshana Bhairava Homam",
                 "Shatru Samhara Homam", "Agora Veerabhadran Homam", "Maha Ganapathi Homam", "Monthly Sankatahara Ganapathi Homam",
                 "Griha Pravesam", "Rahu Ketu Pariharam", "Satyanarayana Pooja", "Mandala Pooja – 48 Days Online"]
        rows.sort(key=lambda r: SHOWN.index(r[0]) if r[0] in SHOWN else 100)
        services = {}
        for i, (name, cat, image, price, top, mode, featured, short) in enumerate(rows, 1):
            svc = Service.objects.create(
                name=name, category=cats[cat], image=self.img(image, "services"), short_description=short,
                description=D.format(name=name), benefits=B, includes=INC, price=Decimal(price),
                max_price=Decimal(top) if top else None, mode=mode, duration="2 – 3 hours",
                location_label="Chennai, Tamil Nadu", is_featured=featured, order=i, is_active=name in SHOWN)
            if top:
                mid = Decimal(round((price + top) / 2 / 500) * 500)
                for j, (pname, pprice, pdesc) in enumerate([
                    ("Basic", price, "Homam with sankalpam, live video link"),
                    ("Standard", mid, "Basic + archana, extra priests and prasadam courier"),
                    ("Grand", top, "Standard + annadhanam and special alankaram"),
                ], 1):
                    ServicePackage.objects.create(service=svc, name=pname, price=Decimal(pprice), description=pdesc, order=j)
            services[name] = svc
        return services

    # ------------------------------------------------------------------ pages
    def seed_pages(self):
        def page(slug, title, order, **kw):
            if kw.get("banner_image"):
                kw["banner_image"] = self.img(kw["banner_image"], "banners")
            return Page.objects.create(slug=slug, title=title, menu_title=kw.pop("menu", title), menu_order=order, **kw)

        home = page("home", "Home", 1, meta_title="Homam & Pooja Services – Vedic Homam, Pooja & Online Rituals")
        page("events", "Events", 2, banner_title="Upcoming Events",
             banner_subtitle="Join our divine events and experience the blessings of the Almighty",
             banner_image="events_havan")
        page("services", "Services", 3, banner_title="Explore Our Services",
             banner_subtitle="Sacred Homam, Pooja and Vedic Services for your spiritual well-being",
             banner_image="temple_fire_banner")
        locations = page("locations", "Locations", 4, show_in_footer=False, banner_title="Our Locations",
                         banner_subtitle="Vedic Homam and Pooja services for devotees across the world",
                         banner_image="ganesha_banner")
        mantras = page("mantras", "Mantras", 5, banner_title="Divine Mantras",
                       banner_subtitle="Explore sacred mantras dedicated to powerful deities and embrace the wisdom of devotional chanting.",
                       banner_image="lakshmi_banner")
        gallery = page("gallery", "Gallery", 6, banner_tag="VISUAL JOURNEY", banner_title="Sacred Moments,",
                       banner_highlight="Beautiful Memories",
                       banner_subtitle="A visual collection of our Homam, Pooja and Vedic traditions.",
                       banner_image="fire_light_banner")
        about = page("about", "About Us", 7, banner_tag="ABOUT SHASTRIGAL", banner_title="S.N. Homam &", banner_highlight="Pooja Services",
                     banner_subtitle="Preserving the essence of traditional Vedic rituals and making sacred religious practices "
                                     "accessible to devotees across the world through online services.",
                     banner_image="fire_light_banner")
        contact = page("contact", "Contact Us", 8, banner_tag="GET IN TOUCH", banner_title="Let's Begin Your",
                       banner_highlight="Divine Journey",
                       banner_subtitle="Schedule a free consultation with our expert team.", banner_image="diya_banner")
        page("cart", "Cart", 9, banner_title="Your Cart", show_in_menu=False, show_in_footer=False)

        # ---------- HOME
        self.section(home, 1, "intro_split", "Home – Our Spiritual Purpose",
                     tag_line="OUR SPIRITUAL PURPOSE", heading="Bringing Ancient Vedic Traditions",
                     highlight="Closer to Every Home",
                     description="Distance should never be a barrier to devotion. Homam & Pooja Services makes traditional Vedic "
                                 "rituals accessible through online Homam and Pooja arrangements for devotees across the world. "
                                 "From sacred fire rituals to special poojas and religious ceremonies, we help you participate in "
                                 "meaningful spiritual practices with the guidance of experienced priests.",
                     image="priests_temple", button_text="Learn More", button_link="/about/",
                     items=[{"title": "Traditional Vedic Practices", "icon": "spa"},
                            {"title": "Experienced Priests", "icon": "groups"},
                            {"title": "Convenient Online Services", "icon": "storefront"},
                            {"title": "Worldwide Devotee Support", "icon": "public"}])
        self.section(home, 2, "card_grid", "Home – Our Services",
                     heading="Our Services", sub_heading="Explore Our Sacred Vedic Services",
                     items=[
                         {"title": "Homam", "icon": "local_fire_department", "image": "homa_firelight",
                          "description": "Perform sacred fire rituals to seek divine blessings, peace, prosperity and well-being.",
                          "button_text": "Explore Homam", "link": "/services/?category=homam"},
                         {"title": "Poojas", "icon": "temple_buddhist", "image": "puja_setup",
                          "description": "Participate in traditional Vedic poojas performed with devotion for your spiritual needs.",
                          "button_text": "Explore Poojas", "link": "/services/?category=poojas"},
                         {"title": "Other Services", "icon": "temple_hindu", "image": "k1",
                          "description": "Traditional ceremonies, Kumbabhishekam and other sacred religious services.",
                          "button_text": "Explore Services", "link": "/services/?category=ceremonies&category=kumbabhishekam"},
                         {"title": "Parihara Poojas", "icon": "self_improvement", "image": "family_homam",
                          "description": "Vedic remedy poojas performed based on astrologers' guidance to seek divine blessings.",
                          "button_text": "Explore Parihara Poojas", "link": "/services/?category=pariharam"}])
        self.section(home, 3, "banner_cta", "Home – Online Pooja Worldwide",
                     heading="Online Pooja", highlight="Worldwide",
                     description="Connect with our Vedic services from anywhere in the world and experience the divine blessings.",
                     background_image="globe_banner", button_text="Explore Online Pooja", button_link="/services/?mode=online",
                     items=[{"title": "Worldwide Services", "icon": "public"},
                            {"title": "Authentic Vedic Rituals", "icon": "local_fire_department"},
                            {"title": "Trusted Priests", "icon": "verified"}])
        self.section(home, 4, "stats", "Home – Counters", background_image="crimson_clean", image="deepam_tall",
                     items=[{"title": "Homam", "value": "2585", "icon": "local_fire_department"},
                            {"title": "Rituals", "value": "3050", "icon": "spa"},
                            {"title": "Clients", "value": "568", "icon": "groups"},
                            {"title": "Online Pooja", "value": "300", "icon": "smart_display"}])
        self.section(home, 5, "info_cards", "Home – Our Devotional Approach",
                     heading="Our Devotional Approach",
                     sub_heading="Every sacred ritual begins with devotion and follows the path of Vedic tradition.",
                     items=[
                         {"title": "Devotee's Prayers", "icon": "self_improvement", "image": "devotee_praying",
                          "description": "Every sacred ritual begins with sincere prayers and devotion. Each prayer reflects the "
                                         "spiritual intentions and heartfelt wishes of devotees seeking divine blessings."},
                         {"title": "Vedic Preparation", "icon": "menu_book", "image": "priest_prep",
                          "description": "Traditional Vedic practices form the foundation of every sacred ritual. From preparation "
                                         "to observance, each procedure follows the principles of ancient Vedic traditions."},
                         {"title": "Sacred Rituals", "icon": "temple_hindu", "image": "priest_homam",
                          "description": "Sacred rituals carry the significance of generations-old spiritual traditions. They bring "
                                         "devotees closer to their faith through meaningful prayers, mantras and religious observances."}])
        self.section(home, 6, "feature_boxes", "Home – The Difference",
                     tag_line="THE DIFFERENCE", heading="Tradition, Devotion & Trust in Every Ritual",
                     sub_heading="We are committed to preserving the authenticity of Vedic traditions while making sacred rituals accessible worldwide.",
                     items=[{"title": "Authentic Vedic Traditions", "icon": "spa", "description": "Every ritual is performed following Vedic practices."},
                            {"title": "Experienced Priests", "icon": "person", "description": "Sacred ceremonies by knowledgeable priests."},
                            {"title": "Worldwide Online Access", "icon": "public", "description": "Connect from any country."},
                            {"title": "Dedicated Service", "icon": "support_agent", "description": "Personal attention always."}])
        self.section(home, 7, "pricing_split", "Home – Begin Your Homam Journey",
                     tag_line="SACRED RITUALS • CLEAR PRICING", heading="Begin Your", highlight="Homam Journey",
                     description="Choose from our traditional Homam services conducted by experienced Vedic priests.",
                     extra_text="₹11,000", image="deepam_peacock", image_2="scriptures_books",
                     button_text="Explore Homam Pricing", button_link="/services/?category=homam",
                     items=[{"title": "Preserving Sacred Traditions for Generations", "value": "ROOTED IN VEDIC WISDOM",
                             "icon": "menu_book",
                             "description": "The Vedas are the foundation of our spiritual practices. We follow traditional Vedic "
                                            "methods to conduct Homam, Pooja and other sacred ceremonies."}])
        self.section(home, 8, "videos", "Home – Videos", heading="Watch Our Pooja & Homam Videos",
                     sub_heading="Explore our traditional Vedic rituals and spiritual ceremonies through videos.",
                     button_text="Watch More on YouTube", button_link="https://www.youtube.com/@HomamPoojaService")
        self.section(home, 9, "reviews", "Home – Google Reviews", heading="Our Google Reviews")
        self.section(home, 10, "cta_banner", "Home – Need Help", heading="Need Help With Homam or Pooja?",
                     description="Connect with our experienced team to know more about our Homam and Pooja services.",
                     background_image="maroon_banner", button_text="Contact Us", button_link="/contact/")

        # ---------- ABOUT
        self.section(about, 1, "who_we_are", "About – Who We Are", heading="Who We Are",
                     description="S.N. Homam & Pooja Services is dedicated to preserving the ancient Vedic traditions and bringing the "
                                 "divine grace to devotees worldwide. We offer authentic Homam, Pooja and religious ceremony services "
                                 "through online arrangements, performed by experienced Vedic priests with devotion and sincerity.")
        self.section(about, 2, "checklist_split", "About – Our Purpose", heading="Our Purpose", image="fire_frame",
                     image_position="left",
                     description="Our primary purpose is to preserve the sanctity of Vedic rituals and make them accessible to "
                                 "devotees everywhere. Through our online Homam and Pooja services, we strive to:",
                     items=[{"title": "Uphold traditional Vedic practices", "icon": "temple_hindu"},
                            {"title": "Provide spiritual services globally", "icon": "public"},
                            {"title": "Spread the divine blessings through authentic rituals", "icon": "auto_awesome"}])
        self.section(about, 3, "info_cards", "About – Our Vedic Principles", heading="Our Vedic Principles",
                     sub_heading="Our services are rooted in the timeless wisdom of the Vedas and guided by traditional Vedic practices.",
                     items=[{"title": "Vedic Tradition", "image": "ab1", "icon": "local_fire_department",
                             "description": "Rituals performed exactly as prescribed in the Vedas."},
                            {"title": "Sacred Scriptures", "image": "ab2", "icon": "auto_stories",
                             "description": "Mantras chanted from authentic scriptures."},
                            {"title": "Traditional Rituals", "image": "ab3", "icon": "temple_buddhist",
                             "description": "Every step follows age-old customs."},
                            {"title": "Devotional Commitment", "image": "ab4", "icon": "volunteer_activism",
                             "description": "Each ritual is done with sincere devotion."}])
        self.section(about, 4, "checklist_split", "About – Our Commitment", heading="Our Commitment to Devotees",
                     image="temple_prayer", image_position="right",
                     description="We are committed to serving devotees across the globe with dedication and care. Our online "
                                 "platform ensures that you can participate in sacred rituals from anywhere in the world, with "
                                 "proper guidance and support from experienced priests.",
                     items=[{"title": "Worldwide Online Services", "icon": "check_circle"},
                            {"title": "Dedicated Support", "icon": "check_circle"},
                            {"title": "Authentic Vedic Rituals", "icon": "check_circle"},
                            {"title": "Spiritual Well-being", "icon": "check_circle"}])
        self.section(about, 5, "simple_cta", "About – Stay Connected", heading="Stay Connected with Our Tradition",
                     description="Let us help you experience the divine through authentic Vedic rituals.",
                     button_text="Get Solution", button_link="/contact/")

        # ---------- GALLERY / MANTRAS / LOCATIONS / CONTACT
        self.section(gallery, 1, "gallery_grid", "Gallery – Captured Moments", heading="Captured Moments")
        self.section(gallery, 2, "videos", "Gallery – Videos", heading="Behind the Sacred Moments")
        self.section(gallery, 3, "simple_cta", "Gallery – Explore", heading="Explore the Divine Journey with Us",
                     button_text="Explore Our Services", button_link="/services/")
        self.section(mantras, 1, "simple_cta", "Mantras – Need Assistance", heading="Need Assistance?",
                     description="Our team is here to help you with any service-related queries.",
                     button_text="Contact Us", button_link="/contact/")
        self.section(locations, 1, "simple_cta", "Locations – Help", heading="Don't see your city?",
                     description="We perform online Homam and Pooja for devotees in every country. Talk to us.",
                     button_text="Contact Us", button_link="/contact/")
        self.section(contact, 1, "contact_cards", "Contact – Address / Phone / Email")
        self.section(contact, 2, "contact_form", "Contact – Free Consultation", heading="Schedule a",
                     highlight="Free Consultation", image="sudarshana",
                     description="Share your requirements with us. Our team will get back to you with the best solutions.",
                     button_text="Submit Enquiry")
        self.section(contact, 3, "map", "Contact – Visit Our Location", heading="Visit Our Location",
                     button_text="Get Directions")
        self.section(contact, 4, "simple_cta", "Contact – We're Here to Help", heading="We're Here to Help You",
                     description="Connect with our team for guidance about Homam, Pooja and Vedic services.",
                     button_text="Explore Our Services", button_link="/services/")

    def seed_slides(self):
        # The three slides of the design (admin → Home Banner Slides; "Slide design" picks the layout)
        slides = [
            ("|| Om Sri Ganeshaya Namaha ||", "Sri Lakshmi Ganapathi Homam",
             "Invoke the blessings of Lord Ganesha for removal of obstacles and success.", "havan_sanctum", "left"),
            ("|| Om Sri Chandikayai Namaha ||", "Chandi Homam",
             "A powerful Vedic fire ritual dedicated to Goddess Durga, invoking divine protection and removing obstacles, "
             "negative energies and evil influences.", "chandi_art", "art"),
            ("|| Om Sri Maha Ganapathaye Namaha ||", "Maha Ganapathi Homam",
             "Experience the transformative power of Maha Ganapathi Homam, a spiritual ritual that removes obstacles and "
             "attracts prosperity.", "ganapathi_art", "art"),
        ]
        for i, (small, title, desc, image, layout) in enumerate(slides, 1):
            HeroSlide.objects.create(small_title=small, title=title, description=desc, image=self.img(image, "slides"),
                                     layout=layout, button_text="Book Homam", button_link="/services/", order=i)

    def seed_collections(self, services):
        reviews = [
            ("ST Rajesh", "Ganpathi homam performed to our fullest satisfaction."),
            ("Baavna Ganesh", "Mr.Sathya was very professional and answered all our queries on time. He suggested the Homam "
                              "based on our need and the entire process was neat. Mr.Sathya and his team explained the benefits "
                              "of each pooja being performed very well. We had a great, delightful and satisfied experience overall!! Thank You!"),
            ("ragos g", "Timely, punctual, knowledgeable."),
            ("Pradeesh S", "Very good service; he clearly explained the significance and reasons behind performing this homam."),
            ("D Ph", "Excellent Puja was done by the priests. I am so thankful that we all could participate in the Homam "
                     "and it was done with proper Vedic Vidhi. I am really thankful."),
            ("Bala Krishnan", "The priest was respectful and performed the rituals well. They are punctual and cooperative. "
                              "I would definitely recommend their service."),
        ]
        dates = ["2 years ago", "2 years ago", "3 years ago", "August 29, 2025", "April 7, 2025", "February 7, 2025"]
        for i, (name, text) in enumerate(reviews, 1):
            Testimonial.objects.create(name=name, review=text, rating=5, time_label=dates[i - 1], order=i)

        videos = [
            ("Varahi Homam | Powerful Remedy for Protection & Prosperity", "", "durga_shrine", True, False),
            ("Maha Sudarshana Homam | Remove Negativity & Bring Peace", "", "sudarshana", True, False),
            ("Ganapathi Homam | Invoke Blessings for New Beginnings", "", "ganesha_glow", True, False),
            ("Vedic Agni Homam Ceremony", "Vedic Agni Homam Ceremony", "shas10", False, True),
            ("Vedic Agni Homam Ceremony – Poornahuti", "Vedic Agni Homam Ceremony", "shas3", False, True),
        ]
        for i, (title, label, thumb, home, gal) in enumerate(videos, 1):
            Video.objects.create(title=title, label=label, thumbnail=self.img(thumb, "videos/thumbs"),
                                 show_on_home=home, show_on_gallery=gal, order=i)

        # Figma gallery shows these 5 (left, left, big centre, right, right); the rest stay hidden in admin
        photos = ["shas", "shas1", "shas2", "shas3", "shas10", "priests_circle", "k2", "k3", "k4", "k5", "k7",
                  "priests_group", "homa_firelight", "priest_homam", "puja_setup", "havan_circle"]
        for i, key in enumerate(photos, 1):
            GalleryImage.objects.create(title=key.replace("_", " ").title(), image=self.img(key, "gallery"),
                                        order=i, is_active=i <= 5)

        mantras = [
            ("Varahi Ashtothram Mantra", "Goddess Varahi", "varahi_mantra",
             "The Varahi Maala Mantra is a powerful hymn that contains the essence of all the mantras related to the goddess.",
             VARAHI_VERSES),
            ("Hanuman Ashtothram Mantra", "Lord Hanuman", "hanuman_mantra",
             "The Hanuman Ashtothara Shatanamavali, or Hanuman Ashtothram, is a sacred mantra consisting of 108 names dedicated to Lord Hanuman.",
             "Om Anjaneyaya Namaha\nOm Mahaviraya Namaha\nOm Hanumate Namaha\nOm Marutatmajaya Namaha"),
            ("Shiva Ashtothram Mantra", "Lord Shiva", "shiva_mantra",
             "Chanting the Shiva Ashtothram is a form of devotional practice that helps individuals establish a deeper connection with Lord Shiva.",
             "Om Shivaya Namaha\nOm Maheshwaraya Namaha\nOm Shambhave Namaha\nOm Pinakine Namaha"),
            ("Subramanya Ashtothram Mantra", "Lord Subramanya", "subramanya_mantra",
             "Lord Subramanya is the son of supreme deities Shiva and Parvati and is the younger brother of Lord Ganesha.",
             "Om Skandaya Namaha\nOm Guhaya Namaha\nOm Shanmukhaya Namaha\nOm Phalanetrasutaya Namaha"),
            ("Ganesha Ashtothram Mantra", "Lord Ganesha", "ganesha_mantra",
             "Lord Ganesha is known as the remover of obstacles. Chanting his names is believed to help overcome challenges and obstacles.",
             "Om Gajananaya Namaha\nOm Ganadhyakshaya Namaha\nOm Vighnarajaya Namaha\nOm Vinayakaya Namaha"),
        ]
        about = {
            "Goddess Varahi": "The Varahi Moola Mantra is a powerful hymn that contains the essence of all the mantras related "
                              "to the goddess. Varahi Devi is the Shakti (feminine energy) and the consort of Varaha, the boar "
                              "avatar of Lord Vishnu. She is associated with strength, courage, and protection, and is often "
                              "worshipped for her ability to overcome obstacles and enemies.",
        }
        for i, (name, deity, image, short, content) in enumerate(mantras, 1):
            # Tamil & Hindi verses are created automatically by Mantra.save()
            Mantra.objects.create(name=name, deity=deity, image=self.img(image, "mantras"), short_description=short,
                                  content=content,
                                  meaning=about.get(deity, short + " Chanting these sacred names with devotion brings peace "
                                                    "of mind, protection and the blessings of the deity."),
                                  order=i)

        Event.objects.create(
            title="48 Days of Divine Worship: Experience Online Pooja for Your Favourite Gods",
            event_type="Online Pooja Event", image=self.img("murugan", "events"), venue="Online (live video)",
            service=services.get("Mandala Pooja – 48 Days Online"), order=1,
            description="Embark on a 48-Day Divine Worship Journey with Our Online Pooja Event! Join us for a 48-day virtual "
                        "pooja experience dedicated to your favourite gods. Whether you're devoted to Lord Shiva, Goddess "
                        "Lakshmi, Lord Ganesha, or any other deity, this event is designed to bring you closer to the divine "
                        "from the comfort of your home.")

    def seed_locations(self, services):
        data = [
            ("USA", "USA", [("Arizona", "AZ"), ("California", "CA"), ("Chicago", "CH"), ("Florida", "FL"),
                            ("Los Angeles", "LA"), ("Miami", "MI"), ("Michigan", "MC"), ("New Jersey", "NJ"),
                            ("New York", "NY")]),
            ("India", "IN", [("Chennai", "CHN"), ("Coimbatore", "CBE"), ("Bengaluru", "BLR"), ("Hyderabad", "HYD")]),
            ("United Kingdom", "UK", [("London", "LDN")]),
            ("Canada", "CA", [("Toronto", "TOR")]),
            ("Australia", "AU", [("Sydney", "SYD"), ("Melbourne", "MEL")]),
            ("Singapore", "SG", [("Singapore", "SG")]),
            ("UAE", "UAE", [("Dubai", "DXB")]),
        ]
        banner = self.img("gopuram_cutout", "locations")
        for ci, (country, code, cities) in enumerate(data, 1):
            c = Country.objects.create(name=country, code=code, order=ci)
            for i, (name, ccode) in enumerate(cities, 1):
                city = City.objects.create(
                    country=c, name=name, code=ccode, order=i, banner_image=banner,
                    intro=f"Devotees in {name} can book authentic Vedic Homam and Pooja services performed by our "
                          f"experienced priests. Take part live through video from your home in {name}, with the sankalpam "
                          f"done in your family's name, gotram and nakshatram.",
                    content="Choose your Homam or Pooja, pick a convenient date and pay securely online. You'll receive a "
                            "confirmation email with all the details, and our team will share the live video link before "
                            "the ritual begins. Prasadam can be couriered to your address.")
                # no services ticked = the city shows every service (tick some in admin to limit a city)

    def seed_admin(self):
        User = get_user_model()
        user, created = User.objects.get_or_create(username="admin", defaults={"email": "admin@example.com"})
        user.is_staff = user.is_superuser = True
        if created:
            user.set_password("admin123")
        user.save()
