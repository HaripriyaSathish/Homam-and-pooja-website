"""Create the Locations-menu category pages from the Figma design (Ceremonies, Kumbabhishekam).

    python manage.py seed_category_pages            # adds pages that don't exist yet
    python manage.py seed_category_pages --images C:/path/to/Homam   # also (re)loads photos from that folder

Safe to run again: an existing page is left alone (edit it in admin → Website Pages).
"""
import io
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from core.models import Page, Section, SectionItem
from services.models import ServiceCategory

# Figma order + icons for Locations → Select Services (two per row)
MENU = [("homam", "local_fire_department"), ("poojas", "emoji_objects"), ("special-homam", "calendar_month"),
        ("japam", "synagogue"), ("monthly-homam", "edit_calendar"), ("astrology-solutions", "star"),
        ("ceremonies", "celebration"), ("kumbabhishekam", "account_balance"), ("pariharam", "volunteer_activism")]

PAGES = {
    "ceremonies": {
        "title": "Ceremonies",
        "meta": "Traditional Vedic ceremonies – birth, marriage, house warming, ancestral rites and festival poojas, "
                "performed by experienced shastrigals. Book online.",
        "sections": [
            dict(layout="page_intro", heading="Ceremonies", image="Vibrant Hindu Puja Ceremony Setup.png", image_position="right",
                 button_text="Book a Ceremony", button_link="/contact/#enquiry",
                 description="At Shastrigal, we perform a wide range of traditional Vedic ceremonies with precision, devotion, and "
                             "authenticity. Rooted in ancient scriptures and guided by experienced Vedic priests, our ceremonies are "
                             "designed to bring divine blessings, remove obstacles, and ensure prosperity in every stage of life.\n\n"
                             "With the convenience of **Pooja service Online**, devotees can now easily book rituals and ceremonies "
                             "from anywhere. Our trusted **Online Pooja services** make it simple to arrange sacred rituals with "
                             "experienced priests while ensuring every ceremony follows authentic Vedic traditions.\n\n"
                             "From birth rituals to marriage ceremonies and spiritual rites, we offer complete support for all "
                             "auspicious and important occasions, ensuring each ritual is conducted properly and meaningfully."),
            dict(layout="topic_split", heading="Birth & Child Ceremonies", image="Devotee Praying Before a Glowing Shrine.png",
                 image_position="left",
                 description="Welcoming a new life is a sacred moment. Through our Online Pooja services, families can easily "
                             "arrange traditional rituals to bless the child with health, intelligence, and prosperity.",
                 items=[("pregnant_woman", "Quick pregnancy & Safe childbirth (Santana Gopala Homam)"),
                        ("face", "Naming ceremony (Namakaranam pooja)"),
                        ("volunteer_activism", "Long Life Blessing (Ayush Homam)"),
                        ("import_contacts", "Vidyarambham (Education Special Homam)")]),
            dict(layout="topic_split", heading="Marriage Ceremonies", image="Generated image 4 (13).png", image_position="right",
                 description="Marriage is one of the most important samskaras in Hindu tradition. With our Pooja service Online, "
                             "you can ensure every ritual is performed flawlessly by experienced priests.",
                 items=[("diversity_3", "Hindu Wedding (Vivaha Homam)"), ("home", "Gruhapravesam for newly married couples"),
                        ("favorite", "Relationship Stability (Uma Maheshwara Homam)"),
                        ("volunteer_activism", "Love and Marriage (Swayamvara Parvathi Homam)")]),
            dict(layout="topic_split", heading="House & Property Ceremonies", image="k3.png", image_position="left",
                 description="Ensure positivity and divine energy in your home or workplace through powerful Vedic rituals. "
                             "Our Online Pooja services help you organize these ceremonies with ease and authenticity.",
                 items=[("landscape", "Bhoomi Pooja (Land Worship, Bhoodevi Japam)"), ("synagogue", "Vastu Shanti (Vastu Homam)"),
                        ("storefront", "Hotel Opening Pooja (Annapurna Homam)"),
                        ("diamond", "Jewellery shop opening Pooja (Lakshmi Kubera Homam)")]),
            dict(layout="topic_list", heading="Spiritual & Ancestral Ceremonies", image="Generated image 6 (1).png",
                 image_position="right",
                 description="Seek blessings, remove doshas, and maintain spiritual harmony through sacred rituals. With Pooja "
                             "service Online, devotees can connect with priests and perform these rituals without hassle.",
                 items=[("local_florist", "Pitru Tarpanam & Shraddha"),
                        ("local_florist", "Amavasya & Pournami Poojas (Pratyangira Devi Homam)"),
                        ("local_florist", "Navagraha Shanti Rituals (Navagraha Homam)"),
                        ("local_florist", "Dosha Nivaran Poojas (Ashlesha Bali Mantra Japam)")]),
            dict(layout="occasion_banner", heading="Special Occasion Ceremonies", image="Generated image 25 (1).png",
                 description="Celebrate festivals and special days with traditional rituals performed by experienced shastrigals. "
                             "Our Online Pooja services make it convenient to participate in these auspicious ceremonies from anywhere.",
                 items=[("local_florist", "Navaratri Pooja"), ("menu_book", "Satyanarayan Pooja"),
                        ("auto_awesome", "Ekadasi, Pradosham & Amavasya rituals"), ("synagogue", "Festival-specific homams and poojas")]),
        ],
    },
    "kumbabhishekam": {
        "title": "Kumbabhishekam",
        "meta": "Temple Kumbabhishekam and Prana Pradishtai by experienced Vedic priests, following authentic Agama procedures.",
        "sections": [
            dict(layout="page_intro", heading="Kumbabhishekam", highlight="Services by Shastrigal", image="k6.png",
                 image_position="right", button_text="Enquire Now", button_link="#enquiry",
                 description="Kumbabhishekam is one of the most sacred temple rituals performed to energize and consecrate a "
                             "temple. This Temple Consecration Ceremony is conducted through powerful Vedic chants, homams, and "
                             "sacred rituals that renew the spiritual energy of the deity. At Shastrigal, experienced priests "
                             "perform traditional Temple Kumbabhishekam ceremonies according to authentic Agama and Vedic procedures.\n\n"
                             "Kumbabhishekam is usually conducted during temple renovations, new temple construction, or when the "
                             "spiritual energy of the temple needs to be revitalized. During the Kumbabhishekam Ceremony, sacred "
                             "water stored in consecrated pots (Kumbams) is energized with powerful mantras and poured over the "
                             "temple tower (Gopuram) and deity.\n\n"
                             "In many temples, this ritual is also referred to as Maha Kumbabhishekam or Maha Samprokshanam, which "
                             "signifies a grand and powerful consecration ceremony that restores the divine presence in the temple."),
            dict(layout="type_cards", heading="Types of Kumbabhishekam",
                 description="Kumbabhishekam is an important Temple Re-Consecration ritual performed to energize and restore the "
                             "spiritual power of a temple. According to temple traditions and Agama scriptures, there are different "
                             "types of Hindu Temple Kumbabhishekam ceremonies depending on the temple’s condition and the purpose "
                             "of the ritual.",
                 cards=[("1. Aavarthana Kumbabhishekam", "This type of Temple Kumbabhishekam is performed periodically to renew "
                         "the spiritual energy of the temple. It is usually conducted once every 12 years.", "k6.png"),
                        ("2. Anavarthana Kumbabhishekam", "Anavarthana Kumbabhishekam Ceremony is performed when a new temple is "
                         "constructed and the deity is installed for the first time.", "k1.png"),
                        ("3. Punaravarthana Kumbabhishekam", "This Temple Re-Consecration ritual is performed when a temple "
                         "undergoes renovation or restoration.", "k1.png"),
                        ("4. Antharitha Kumbabhishekam", "Antharitha Hindu Temple Kumbabhishekam is performed when temple "
                         "worship has been interrupted for a long period.", "k6.png")]),
            dict(layout="red_split", heading="Prana Pradishtai by Shastrigal", image="k5.png", image_position="left",
                 description="Prana Pradishtai is one of the most sacred rituals performed during the installation of a deity in "
                             "a temple or home shrine. This ritual is an important part of the Temple Consecration Ceremony, where "
                             "divine life energy is invoked into the idol so that it becomes spiritually energized and ready for worship.\n\n"
                             "Through powerful Vedic mantras, homams, and traditional Agama procedures, the life force (Prana) of the "
                             "deity is ceremonially established in the idol. At Shastrigal, experienced Vedic priests perform Prana "
                             "Pradishtai with devotion and strict adherence to traditional temple rituals."),
            dict(layout="process_steps", heading="Basic Process of Kumbabhishekam",
                 description="Kumbabhishekam is a sacred Temple Consecration Ceremony performed to energize and restore the "
                             "spiritual power of a temple and its deity. The ritual follows traditional Agama and Vedic procedures "
                             "and is conducted by experienced priests.",
                 steps=[("Temple Purification (Alaya Shuddhi)", "k1.png"), ("Ganapathi Homam", "k2.png"),
                        ("Yagasala Preparation", "k3.png"), ("Kumbha Sthapanam", "k4.png"),
                        ("Homams and Vedic Chanting", "k5.png"), ("Final Kumbabhishekam Ceremony", "k6.png"),
                        ("Maha Deeparadhana", "k7.png")]),
            dict(layout="enquiry_split", heading="Planning a", highlight="Kumbabhishekam Ceremony?", extra_text="Kumbabhishekam",
                 button_text="Submit Enquiry",
                 description="Connect with Shastrigal to discuss your temple consecration requirements and ceremony arrangements."),
        ],
    },
}


def webp(folder, name, max_w=1400):
    if not folder or not name:
        return None
    path = Path(folder) / name
    if not path.exists():
        return None
    from PIL import Image
    im = Image.open(path).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=84)
    return ContentFile(buf.getvalue(), name=Path(name).stem.replace(" ", "_").lower()[:40] + ".webp")


class Command(BaseCommand):
    help = "Create the Ceremonies / Kumbabhishekam pages (Locations menu → Select Services)."

    def add_arguments(self, parser):
        parser.add_argument("--images", help="Folder with the design photos (from Homam.zip)")

    def handle(self, *args, **opts):
        folder = opts.get("images")
        for i, (slug, icon) in enumerate(MENU, 1):
            ServiceCategory.objects.filter(slug=slug).update(menu_order=i, icon=icon)

        def img(name, max_w=1400):
            return webp(folder, name, max_w)

        for slug, data in PAGES.items():
            if Page.objects.filter(slug=slug).exists():
                self.stdout.write(f"  {slug}: page already exists – skipped")
                continue
            page = Page.objects.create(slug=slug, title=data["title"], menu_title=data["title"], show_in_menu=False,
                                       show_in_footer=False, meta_description=data["meta"], menu_order=50)
            for order, spec in enumerate(data["sections"], 1):
                spec = dict(spec)
                items = spec.pop("items", [])
                cards = spec.pop("cards", [])
                steps = spec.pop("steps", [])
                image = spec.pop("image", None)
                sec = Section(page=page, order=order * 10, admin_label=f"{data['title']} – {spec['heading']}", **spec)
                if image:
                    f = img(image)
                    if f:
                        sec.image.save(f.name, f, save=False)
                sec.save()
                for n, (ic, title) in enumerate(items, 1):
                    SectionItem.objects.create(section=sec, icon=ic, title=title, order=n)
                for n, (title, text, im) in enumerate(cards, 1):
                    it = SectionItem(section=sec, title=title, description=text, link="#enquiry", button_text="More Info", order=n)
                    f = img(im, 700)
                    if f:
                        it.image.save(f.name, f, save=False)
                    it.save()
                for n, (title, im) in enumerate(steps, 1):
                    it = SectionItem(section=sec, title=title, order=n)
                    f = img(im, 500)
                    if f:
                        it.image.save(f.name, f, save=False)
                    it.save()
            self.stdout.write(self.style.SUCCESS(f"  {slug}: page created with {len(data['sections'])} sections"))
