"""Services & Gallery SEO documents (Dec 2026): banner / meta text, the new page sections, gallery photo captions,
YouTube links from the client's channel (the videos the old shastrigal.net used) and the old site's Google reviews.
Text is only written where it is still the old default or empty, so admin edits are never overwritten."""
import re

from django.db import migrations

WA = "whatsapp"

SERVICES_SECTIONS = [
    dict(layout="svc_needs", order=10, admin_label="Services – Find the Right Ritual",
         tag_line="CHOOSE BY NEED", heading="Find the Right Ritual for Your Need",
         sub_heading="Not sure of the ritual name? Start with what your family is seeking, and we will show you where to begin.",
         items=[
             ("Remove Obstacles", "Ganapathi Homam and other traditional Hindu rituals performed to seek blessings before new ventures and important beginnings.", "emoji_objects", "Deity Specific Homams", "?category=deity-specific-homams#all-services"),
             ("Prosperity & Success", "Lakshmi Pooja and Homams dedicated to Goddess Lakshmi and Tripura Sundari, performed to seek prosperity and family well-being.", "diamond", "Deity Specific Homams", "?category=deity-specific-homams#all-services"),
             ("Health & Long Life", "Ayush Homam and Shanthi Homams performed to seek good health, longevity and peace during important life milestones.", "favorite", "Longevity / Shanthi Homams", "?category=longevity-shanthi-homams#all-services"),
             ("Planetary Harmony", "Navagraha Homams dedicated to the nine planetary deities, performed to seek harmony and peace in life.", "brightness_7", "Navagraha Homams", "?category=navagraha-homams#all-services"),
             ("Protection & Peace", "Durga Homam and Chandi Homam performed by Vedic priests to seek divine protection, strength and peace.", "verified", "Deity Specific Homams", "?category=deity-specific-homams#all-services"),
             ("New Beginnings", "Traditional Hindu ceremonies, including Griha Pravesam and naming ceremonies, for important family occasions.", "cottage", "Ceremonies", "?category=ceremonies#all-services"),
             ("Temple & Community", "Kumbabhishekam and traditional temple rituals performed for temples and religious communities.", "temple_hindu", "Kumbabhishekam", "?category=kumbabhishekam#all-services"),
         ]),
    dict(layout="svc_help", order=20, admin_label="Services – Not Sure Which Ritual",
         tag_line="WE WILL GUIDE YOU", heading="Not Sure Which Ritual to Choose?",
         description="Every family's needs are different. Tell our team about the occasion and share the names and birth stars of those the ritual is for. We will help you choose suitable Homam and Pooja services and an auspicious time. Our Vedic astrology guidance can help if you need further assistance.",
         button_text="Ask Our Team", button_link=WA,
         button2_text="See Astrology Solutions", button2_link="?category=astrology-solutions#all-services"),
    dict(layout="svc_included", order=30, admin_label="Services – What Is Included",
         tag_line="CLEAR & SIMPLE", heading="What Is Included With Every Ritual",
         sub_heading="We want you to know exactly what your booking covers before you pay.",
         extra_text="Pricing guide",
         description="Your price depends on the ritual and the number of pandits you choose. Prices are shown on every ritual page. If you would like a total before booking, ask our team.",
         items=[
             ("Experienced Priests", "Your ritual is performed by experienced Shastrigals, following Vedic procedure.", "workspace_premium"),
             ("Sankalpam in Your Name", "The ritual is offered for your family, using the details you share.", "family_restroom"),
             ("Your Choice of Priests", "Select the number of pandits when you book. The price shown reflects your choice.", "groups"),
             ("In Person or Online", "Be present for the ritual, or follow it live over video, where the ritual offers it.", "smart_display"),
             ("Guidance Before and After", "Our team explains what to prepare and stays in touch after the ritual.", "support_agent"),
             ("Ritual Materials", "Our team tells you which samagri is arranged by us and what the family should keep ready.", "local_florist"),
         ]),
    dict(layout="svc_steps", order=40, admin_label="Services – How Booking Works",
         tag_line="4 EASY STEPS", heading="How Booking Works",
         button_text="Contact Us to Book", button_link="/contact/",
         items=[
             ("Choose Your Ritual", "Browse by category or need, then open the ritual that suits your family.", "auto_stories"),
             ("Select Your Options", "Pick how you would like to take part and the number of pandits.", "check_circle"),
             ("Share Your Details", "Give us the names, gotra and nakshatra for the sankalpam.", "edit_calendar"),
             ("Confirm the Time", "We fix the muhurtham and share it in your local time, then perform the ritual with you.", "schedule"),
         ]),
    dict(layout="svc_spotlight", order=50, admin_label="Services – Monthly Homam spotlight",
         tag_line="MONTHLY HOMAM", heading="Monthly Homam: Blessings All Year Round",
         description="Some families choose to perform a Homam every month as part of their spiritual practice. With our Monthly Homam service, a ritual is performed for your family each month, allowing you to continue your prayers and traditions throughout the year.",
         image="services/svc-monthly-pournami.webp", image_alt="Homam fire prepared for a monthly Pournami Homam",
         button_text="View Monthly Homams", button_link="?category=monthly-homam#all-services",
         items=[(m, "", "", "", "") for m in ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")]),
    dict(layout="faq", order=60, admin_label="Services – FAQ", heading="Frequently Asked Questions",
         items=[
             ("How do I choose the right homam or pooja?", "Browse our Homam and Pooja categories based on your family's needs or occasion. If you are unsure which ritual is suitable, contact our team for guidance on choosing a ritual and an auspicious time."),
             ("Can I take part in person or online?", "Many of our rituals offer both in-person and online participation. Check the availability shown on the individual ritual page or contact our team to confirm the options for your chosen Homam or Pooja."),
             ("What does the price include?", "The price depends on the selected ritual and the number of pandits. Each ritual page displays its price and available details. Contact our team if you need clarification about the inclusions before booking."),
             ("Can I choose the number of priests?", "Yes. You can select the number of pandits on each ritual page, and the price depends on your choice."),
             ("How long does a ritual take?", "Timing depends on the ritual. Our team will tell you the usual duration of your chosen ritual when you book."),
             ("How early should I book?", "We suggest booking as early as you can, especially for festival days and auspicious dates."),
             ("What do I need to arrange?", "Our team will tell you what to keep ready before your ritual."),
             ("I cannot find my ritual. Can you help?", "Yes. Tell us what you need and our team will advise. Special Homams can be planned around your requirements."),
         ]),
    dict(layout="simple_cta", order=70, admin_label="Services – Closing banner",
         heading="Can't Find Your Ritual? Tell Us What You Need",
         description="Looking for a specific Homam, Pooja or Hindu ceremony? Tell us about your family's requirements. Our team will help you find a suitable ritual and guide you through the booking process, wherever you live.",
         button_text="Contact Us", button_link="/contact/", button2_text="Chat on WhatsApp", button2_link=WA),
]

GALLERY_NEW = [
    dict(layout="gal_moments", order=10, admin_label="Gallery – Moments From Our Rituals",
         tag_line="OUR RITUALS", heading="Moments From Our Rituals",
         description="Every homam begins with a flame and a sankalpam. This gallery is a visual record of Hindu rituals and Vedic rituals performed by our priests, from the lighting of the fire to the final offering. See how each ceremony is carried out with care, and what your own ceremony can look like.",
         items=[("Homams Performed", "", "local_fire_department", "", "", "2585"),
                ("Rituals Completed", "", "spa", "", "", "3050"),
                ("Vedic Priests", "", "groups", "", "", "50+")]),
    dict(layout="gal_albums", order=30, admin_label="Gallery – Featured Ritual Albums",
         tag_line="RITUAL ALBUMS", heading="Featured Ritual Albums",
         sub_heading="See how our most requested rituals are performed, one album at a time, from Ganapathi Homam and Navagraha Homam to Durga Homam and home ceremonies.",
         extra_text="An album is added once it has at least six good photos.",
         items=[
             ("Ganapathi Homam", "The first prayer before any new beginning, offered to Lord Ganapathi. See how our priests perform a Ganapathi Homam.", "services/ganesha_glow.webp", "Lord Ganapathi glowing beside the sacred fire for a Ganapathi Homam", "Book This Homam", "/services/maha-ganapathi-homam/"),
             ("Navagraha Homam", "A Navagraha pooja and homam to the nine planetary deities, performed with the chanting of each planet's mantras.", "services/navagraha.webp", "The nine planetary deities honoured in a Navagraha homam", "Book This Homam", "/services/navagraha-homam/"),
             ("Durga Homam", "A Durga Homam offered to Goddess Durga with devotion, for strength and protection.", "services/durga_homam.webp", "Durga Homam offered to Goddess Durga with lamps and flowers", "Book This Homam", "/services/durga-homam/"),
             ("Tripura Sundari Homam", "A Tripura Sundari Homam offered to Goddess Tripura Sundari, for abundance and well-being.", "services/lotus_goddess.webp", "Tripura Sundari Homam: the Goddess seated on a lotus with lamps", "Book This Homam", "/services/tripura-sundari-homam/"),
             ("Griha Pravesam and Ceremonies", "Auspicious home and family ceremonies, such as Griha Pravesh Pooja, guided step by step.", "services/ceremony-house.webp", "Griha Pravesh puja ceremony arranged for the house-entering ritual", "Book This Ceremony", "/services/griha-pravesam/"),
         ]),
    dict(layout="gal_prep", order=50, admin_label="Gallery – Preparing for the Fire (shows once photos are added)",
         tag_line="BEFORE THE FLAME", heading="Preparing for the Fire",
         description="Every Vedic ritual starts well before the flame. Our priests handle the ritual preparation with care: they prepare the homam kund, arrange the kalasam and the offerings, and set the altar, so that when the ceremony begins, everything is ready.",
         items=[("Preparing the homam kund", "Priest preparing a brick homam kund before a ritual"),
                ("Arranging the kalasam and offerings", "Priest arranging kalasams and offerings beside a homam kund"),
                ("Setting the altar", "Altar being decorated with flowers and lamps before a pooja")]),
    dict(layout="reviews", order=60, admin_label="Gallery – What Devotees Say", heading="What Devotees Say",
         sub_heading="Rated Excellent on Google, from 30 reviews."),
    dict(layout="gal_share", order=70, admin_label="Gallery – Share Your Moments",
         heading="Share Your Moments With Us",
         description="Did we perform a homam or pooja for your family? Send us a photo or a few words about the day. With your permission, we may feature your moments in the Shastrigal gallery.",
         button_text="Share on WhatsApp", button_link=WA),
    dict(layout="gal_modes", order=80, admin_label="Gallery – In Person or Online",
         tag_line="TAKE PART YOUR WAY", heading="Be There in Person or Online",
         description="Whether you stand beside the fire or join live from another part of the world, your family's sankalpam is made and your ritual is performed with the same care.",
         button_text="Explore Our Services", button_link="/services/", button2_text="See Where We Serve", button2_link="/locations/",
         items=[("In person", "Stand beside the fire.", "temple_hindu"), ("Live online", "Join from anywhere.", "smart_display")]),
    dict(layout="gal_social", order=90, admin_label="Gallery – Follow Our Journey",
         tag_line="STAY CONNECTED", heading="Follow Our Journey",
         sub_heading="See new rituals, festival days and moments from our priests as they happen."),
    dict(layout="faq", order=100, admin_label="Gallery – FAQ", heading="Frequently Asked Questions",
         items=[
             ("Are the photos and videos in the Shastrigal gallery from real rituals?", "Yes. The homam gallery and pooja gallery show rituals performed by Shastrigal priests."),
             ("Will I receive photos or a video of my own ritual?", "Please ask our team when you book."),
             ("Can I watch homam videos or pooja videos before I book?", "Yes. Our videos show how a homam and a pooja are performed. You can also speak to our team, who will explain each step."),
             ("How often is the gallery updated?", "We add new photos and videos as new rituals are performed."),
             ("May I use your gallery photos?", "Please write to us first. Our photos show real devotees and priests, and we protect their privacy."),
             ("Can I be part of the gallery?", "If you would like your ceremony to feature, tell our team. We only show devotees with their permission."),
         ]),
]

# image file -> (caption, alt text, category)  – Gallery SEO document 3.3
PHOTOS = {
    "gallery/shas.webp": ("Priests chanting together around the homam fire", "Homam photo: group of priests seated around a brick homam kund with flames rising", "homam"),
    "gallery/shas2.webp": ("A priest offering a prayer by the sacred fire", "Priest in a white dhoti raising his hands beside a homam fire during a Hindu ritual", "homam"),
    "gallery/shas3.webp": ("The deity altar, decorated with flowers and offerings", "Pooja photo: decorated deity altar with flower garlands and fruits arranged on a red cloth", "pooja"),
    "gallery/shas1.webp": ("Priests performing the homam together", "Priests seated around a homam kund during a Vedic ritual", "homam"),
    "gallery/shas10.webp": ("Offering ghee into the flames", "Priests offering ghee into the homam fire during a Vedic ceremony", "homam"),
}

# YouTube channel @HomamPoojaService – the old site's videos + ritual videos (title, url, home, gallery, alt)
VIDEO_LINKS = {   # existing records: title starts with -> link
    "Varahi Homam": "https://www.youtube.com/watch?v=1n4LcwoJ2B8",
    "Maha Sudarshana Homam": "https://www.youtube.com/watch?v=a2XJnOOKEYY",
    "Ganapathi Homam": "https://www.youtube.com/watch?v=eshgikTdfWA",
}
NEW_VIDEOS = [
    ("Powerful Rudrabhishekam Full Ritual", "Rudrabhishekam", "https://www.youtube.com/watch?v=jMBUMynx3T4", "Video preview: priests performing Rudrabhishekam with offerings"),
    ("Maha Chandi Homam", "Chandi Homam", "https://www.youtube.com/watch?v=tBKoCHFE8Pc", "Video preview: priests performing a Maha Chandi Homam beside the fire"),
    ("Dhanvantari Homam", "Dhanvantari Homam", "https://www.youtube.com/watch?v=XuNmPuxeZtE", "Video preview: a Dhanvantari Homam fire with offerings"),
]

# Google reviews shown on the old site (Trustindex widget: Excellent, 30 reviews)
REVIEWS = [
    ("Pradeesh S", "Very good service; he clearly explained the significance and reasons behind performing this homam.", "1 year ago"),
    ("D Ph", None, "1 year ago"),
    ("Bala Krishnan", None, "1 year ago"),
    ("Yalini", "Exceptional Experience! We're thrilled with the outstanding service provided by Sasthrigal for our Graha Pravesam ceremony! Punctual, knowledgeable, and clear explanations of each pooja made the experience truly special. Highly recommended! 5/5 stars", "1 year ago"),
    ("Priya", "The way of approach is too good & we have fixed it two day before, it was arranged very well & the Pooja items were well planned and also on time. We are very grateful to have this wonderful experience. House warming was highly satisfied. Thank you very much", "2 years ago"),
    ("Ram prathap", "We have taken homam service. They did best in utmost all areas like by explaining all homa + mantras recite purpose. We booked 3 pandits and came at 4.10am, completed the homam with utmost devotion. We are completely satisfied with their homam service...", "2 years ago"),
    ("ST Rajesh", None, "2 years ago"),
    ("Baavna Ganesh", None, "2 years ago"),
    ("ragas g", None, "3 years ago"),
]


def _set(obj, field, value, old=("",)):
    if getattr(obj, field) in old:
        setattr(obj, field, value)


def _make_sections(Section, Item, page, specs):
    have = set(page.sections.values_list("layout", flat=True))
    for spec in specs:
        spec = dict(spec)
        items = spec.pop("items", [])
        if spec["layout"] in have and spec["layout"] not in ("faq",):
            continue
        if spec["layout"] == "faq" and page.sections.filter(layout="faq").exists():
            continue
        sec = Section.objects.create(page=page, **spec)
        for n, it in enumerate(items):
            it = list(it) + [""] * (6 - len(it))
            if spec["layout"] == "gal_albums":
                title, text, image, alt, btn, link = it
                Item.objects.create(section=sec, order=n, title=title, description=text, image=image, image_alt=alt,
                                    button_text=btn, link=link, value="Album")
            elif spec["layout"] == "gal_prep":
                Item.objects.create(section=sec, order=n, title=it[0], image_alt=it[1])
            elif spec["layout"] == "faq":
                Item.objects.create(section=sec, order=n, title=it[0], description=it[1])
            else:
                title, text, icon, btn, link, value = it
                Item.objects.create(section=sec, order=n, title=title, description=text, icon=icon,
                                    button_text=btn, link=link, value=value)


def forwards(apps, schema_editor):
    Page = apps.get_model("core", "Page")
    Section = apps.get_model("core", "Section")
    Item = apps.get_model("core", "SectionItem")
    Photo = apps.get_model("core", "GalleryImage")
    Video = apps.get_model("core", "Video")
    Review = apps.get_model("core", "Testimonial")
    Service = apps.get_model("services", "Service")

    # ---- Services page
    svc = Page.objects.filter(slug="services").first()
    if svc:
        _set(svc, "banner_title", "Our Services: Sacred Homams, Poojas & Vedic Rituals for Every Occasion", ("", "Explore Our Services"))
        _set(svc, "banner_subtitle", "Choose from 150+ rituals performed by experienced Vedic priests, in person or online. Find the right homam or pooja for your family, then book in a few clicks.",
             ("", "Sacred Homam, Pooja and Vedic Services for your spiritual well-being"))
        _set(svc, "banner_button_text", "Browse All Rituals"); _set(svc, "banner_button_link", "#all-services")
        _set(svc, "banner_button2_text", "Talk to Our Team"); _set(svc, "banner_button2_link", WA)
        _set(svc, "meta_title", "Our Services | Shastrigal Homam, Pooja & Vedic Rituals")
        _set(svc, "meta_description", "Explore 150+ Homam and Pooja services by experienced Vedic priests. Choose online or in-person Hindu rituals for your family and book with Shastrigal.")
        svc.save()
        _make_sections(Section, Item, svc, SERVICES_SECTIONS)

    # one name style on every card: "… Homam" with a capital H
    for s in Service.objects.all():
        fixed = re.sub(r"\bhomam\b", "Homam", s.name)
        if fixed != s.name:
            Service.objects.filter(pk=s.pk).update(name=fixed)

    # ---- Gallery page
    gal = Page.objects.filter(slug="gallery").first()
    if gal:
        _set(gal, "banner_title", "Shastrigal Gallery:", ("", "Sacred Moments,"))
        _set(gal, "banner_highlight", "Sacred Moments, Beautiful Memories", ("", "Beautiful Memories"))
        _set(gal, "banner_subtitle", "Welcome to the Shastrigal gallery. Step inside our homams, poojas and Vedic ceremonies through homam photos, pooja photos and videos of rituals performed by our priests. See the fire, hear the mantras and feel the devotion.",
             ("", "A visual collection of our Homam, Pooja and Vedic traditions."))
        _set(gal, "banner_button_text", "View Photos"); _set(gal, "banner_button_link", "#photos")
        _set(gal, "banner_button2_text", "Watch Videos"); _set(gal, "banner_button2_link", "#videos")
        _set(gal, "banner_image_alt", "Vedic priest offering ghee with a ladle into a blazing homam fire between tall brass lamps")
        _set(gal, "meta_title", "Shastrigal Gallery | Homam Photos, Pooja Photos & Videos")
        _set(gal, "meta_description", "Browse the Shastrigal gallery of homam photos, pooja photos and ritual videos. See Vedic priests perform Ganapathi Homam, Durga Homam and more with devotion.")
        gal.save()
        for sec in gal.sections.all():
            if sec.layout == "gallery_grid":
                _set(sec, "heading", "Captured Moments: Homam Photos and Pooja Photos", ("", "Captured Moments"))
                _set(sec, "sub_heading", "Welcome to our homam gallery and pooja gallery. Browse photos of our rituals, select a category to see more, and click any photo to view it larger.")
                _set(sec, "button_text", "Load More Photos")
                sec.order = 20
            elif sec.layout == "videos":
                _set(sec, "sub_heading", "Watch homam videos and pooja videos that show our priests at work, from the first mantra to the final offering. Each video shows a real ritual.")
                _set(sec, "button_text", "Watch on YouTube")
                sec.order = 40
            elif sec.layout == "simple_cta":
                _set(sec, "heading", "Be Part of the Next Sacred Moment", ("", "Explore the Divine Journey with Us"))
                _set(sec, "description", "Let us perform a homam or pooja for your family, with the same devotion you see in the Shastrigal gallery.")
                _set(sec, "button_text", "Explore Our Services"); _set(sec, "button_link", "/services/")
                _set(sec, "button2_text", "Talk to Our Team"); _set(sec, "button2_link", WA)
                sec.order = 110
            sec.save()
        _make_sections(Section, Item, gal, GALLERY_NEW)

    for img, (caption, alt, cat) in PHOTOS.items():
        for p in Photo.objects.filter(image=img):
            if not p.title or re.fullmatch(r"Shas\d*", p.title):
                p.title = caption
            _set(p, "alt_text", alt)
            p.category = cat
            p.save()

    # ---- Videos: YouTube links (none of the five videos had one, so none could play)
    for v in Video.objects.all():
        for start, url in VIDEO_LINKS.items():
            if v.title.startswith(start) and not v.youtube_url and not v.video_file:
                v.youtube_url = url
                v.show_on_gallery = True
                v.save()
        if v.title.startswith("Vedic Agni Homam Ceremony") and not v.youtube_url and not v.video_file:
            v.show_on_gallery = False          # no video behind these two covers, and both had the same title
            v.save()
    for n, (title, label, url, alt) in enumerate(NEW_VIDEOS):
        if not Video.objects.filter(youtube_url=url).exists():
            Video.objects.create(title=title, label=label, youtube_url=url, thumbnail_alt=alt,
                                 show_on_home=False, show_on_gallery=True, order=20 + n)

    # ---- Google reviews from the old site
    for n, (name, text, when) in enumerate(REVIEWS):
        r = Review.objects.filter(name__iexact=name).first() or (Review.objects.filter(name="ragos g").first() if name == "ragas g" else None)
        if r:
            r.name = name
            r.time_label = when
            r.order = n
            r.save()
        elif text:
            Review.objects.create(name=name, review=text, rating=5, time_label=when, order=n)


class Migration(migrations.Migration):
    dependencies = [("core", "0037_seo_sections_gallery_fields"), ("services", "0045_festival_offers")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
