"""SEO content for the Home, About Us and Contact Us pages (Shastrigal SEO content documents):
meta tags, replaced paragraphs, picture descriptions (alt text), FAQ sections, footer copyright.
Rows are found by page + design + heading, so the same changes apply to every database."""
from django.db import migrations

HOME, ABOUT, CONTACT = "home", "about", "contact"

PAGES = {
    HOME: {
        "meta_title": "Online Pooja Booking | Homam & Pooja Services | Shastrigal",
        "meta_description": "Book online Pooja and Homam with experienced Vedic priests at Shastrigal. Arrange traditional "
                            "Hindu rituals from the USA, UK, Canada, Australia and worldwide.",
    },
    ABOUT: {
        "meta_title": "About Shastrigal | Pooja Pandit Services Worldwide",
        "meta_description": "Discover ancient Vedic traditions and experience the spiritual significance of sacred Homam, "
                            "divine blessings and authentic rituals for devotees worldwide.",
        "banner_subtitle": "Facing life's challenges? Our Vedic astrology guidance and traditional Parihara Poojas offer "
                           "spiritual remedies to help overcome obstacles and bring positive changes to your life.",
        "banner_image_alt": "Vedic priest offering ghee with a ladle into a blazing homam fire between tall brass lamps in a temple hall",
    },
    CONTACT: {
        "meta_title": "Contact Shastrigal | Homam & Pooja Enquiries Worldwide",
        "meta_description": "Contact Shastrigal to enquire about sacred Homam and Pooja rituals. Call, email or schedule a "
                            "free consultation with our team from anywhere in the world.",
        "banner_title": "Let's Begin Your",
        "banner_highlight": "Divine Journey with Shastrigal",
        "banner_subtitle": "Contact Shastrigal for Homam and Pooja services. Schedule a free consultation with our expert team.",
        "banner_image_alt": "Brass traditional lamp with lit flames in a temple hall, welcoming devotees to contact Shastrigal",
    },
}

SLIDES = {   # slide title -> new text
    "Sri Lakshmi Ganapathi Homam": {
        "description": "Book pooja online and invoke the blessings of Lord Ganesha for the removal of obstacles and "
                       "success with a Sri Lakshmi Ganapathi Homam.",
        "image_alt": "Vedic priest in a white dhoti performing a Sri Lakshmi Ganapathi Homam beside a sacred fire, with "
                     "brass lamps and a golden Lakshmi Ganapathi idol in a temple hall"},
    "Maha Ganapathi Homam": {
        "description": "Book Maha Ganapathi Homam online, a spiritual ritual by Vedic priests that removes obstacles and "
                       "attracts prosperity.",
        "image_alt": "Golden Lord Ganesha idol with red and yellow flower garlands between hanging brass lamps in a temple hall"},
    "Chandi Homam": {
        "description": "Book Chandi Homam online, a powerful Vedic fire ritual to Goddess Durga for divine protection and "
                       "the removal of obstacles and negative energies.",
        "image_alt": "Goddess Durga seated on a tiger with a sword, trident and lotus, surrounded by brass lamps in a golden temple"},
}

# (page, design, current heading) -> section fields, and {item title: item fields}
SECTIONS = [
    (HOME, "intro_split", "Bringing Ancient Vedic Traditions", {
        "heading": "Unlock the Power of Pariharam,", "highlight": "Homam and Vedic rituals",
        "description": "Distance should never be a barrier to devotion. S.N. Homam & Pooja Services makes it easy to book "
                       "online pooja and arrange Homam and Pooja services for devotees across the world. Our Vedic "
                       "astrologers understand the significance of these rituals in dispelling negativity and inviting "
                       "positivity into your life. From sacred fire rituals to special Poojas and religious ceremonies, our "
                       "experienced Vedic priests guide you through every step, wherever you live.",
        "image_alt": "Group of Vedic priests seated around a sacred homam fire pit with brass lamps and a decorated deity in a temple",
    }, {}),
    (HOME, "card_grid", "Our Services", {
        "heading": "Your Gateway to Overcoming Obstacles",
        "sub_heading": "Discover our sacred Homam, traditional Poojas and special Vedic ceremonies, performed with devotion "
                       "and guided by experienced Vedic priests.",
    }, {
        "Homam": {"description": "Book Homam online and perform sacred fire rituals to seek divine blessings, peace, "
                                 "prosperity and well-being.",
                  "image_alt": "Priest offering ghee into a sacred homam fire surrounded by brass lamps and flowers"},
        "Poojas": {"description": "Book puja online and take part in traditional Vedic poojas performed with devotion for "
                                  "your spiritual needs.",
                   "image_alt": "Priest arranging a kalasam with coconut, flowers and offerings for a traditional pooja"},
        "Other Services": {"description": "Traditional Hindu ceremonies, Kumbabhishekam and other sacred religious "
                                          "services led by Vedic priests.",
                           "image_alt": "Colourful gopuram tower of a South Indian temple against a blue sky"},
        "Parihara Poojas": {"image_alt": "Priests performing a parihara pooja at a homam fire with fruits, coconuts and flowers"},
    }),
    (HOME, "banner_cta", "Online Pooja", {
        "description": "Bringing sacred traditions closer to you, wherever you are in the world. Experience the divine "
                       "blessings of our Vedic rituals from the comfort of your home.",
        "image_alt": "Golden globe with a brass lamp and pink lotus flowers, showing online pooja for devotees worldwide",
    }, {}),
    (HOME, "stats", "", {}, {
        "Homam": {"title": "Homams Performed"}, "Rituals": {"title": "Rituals Performed"},
        "Clients": {"title": "Devotees Served"}, "Online Pooja": {"title": "Online Poojas"},
    }),
    (HOME, "info_cards", "Our Devotional Approach", {"heading": "Every Ritual Begins with Devotion"}, {
        "Devotee's Prayers": {"image_alt": "Woman in a red saree with jasmine flowers praying with folded hands before a "
                                           "decorated goddess idol and brass lamps"},
        "Vedic Preparation": {"description": "Traditional Vedic practices form the foundation of every sacred ritual. From "
                                             "preparation to observance, each pooja and homam follows the principles of "
                                             "ancient Vedic traditions.",
                              "image_alt": "Priest preparing flowers, a kalasam and offerings in front of a homam fire in a temple"},
        "Sacred Rituals": {"description": "Hindu Pooja and Homam carry forward generations of spiritual traditions, "
                                          "bringing devotees closer to their faith through meaningful prayers, mantras "
                                          "and religious observances.",
                           "image_alt": "Priest offering materials into a blazing homam fire with incense sticks and flowers"},
    }),
    (HOME, "feature_boxes", "Tradition, Devotion & Trust in Every Ritual", {
        "sub_heading": "We preserve the authenticity of Vedic traditions while making online pooja and Vedic priest "
                       "services accessible to devotees worldwide.",
    }, {
        "Experienced Priests": {"description": "Pooja and homam by knowledgeable Vedic priests."},
        "Worldwide Online Access": {"description": "Book pooja online from any country."},
    }),
    (HOME, "pricing_split", "Begin Your", {
        "description": "Choose from our Homam and Pooja services, arranged online with experienced Vedic priests.",
        "image_alt": "Brass peacock lamp with white jasmine flowers beside the four Vedas and a Kalasam with coconut on a wooden table",
    }, {
        "Preserving Sacred Traditions for Generations": {
            "description": "The Vedas are the foundation of our spiritual practices. We follow traditional Vedic methods "
                           "to conduct Homam and Pooja services and other sacred ceremonies for devotees in India and overseas."},
    }),
    (HOME, "videos", "Watch Our Pooja & Homam Videos", {
        "heading": "Experience Our Sacred Homam & Pooja Rituals",
        "sub_heading": "Watch our priests perform sacred Pooja and Homam rituals, including Varahi, Maha Sudarshana and "
                       "Ganapathi Homam.",
    }, {}),
    (HOME, "reviews", "Our Google Reviews", {"heading": "Trusted by Devotees Worldwide"}, {}),
    (HOME, "cta_banner", "Need Help With Homam or Pooja?", {
        "description": "Connect with our experienced team to book puja online or to learn more about our Homam and Pooja services.",
        "image_alt": "Sacred homam fire with a brass lamp and a bowl of red and yellow flowers",
    }, {}),

    (ABOUT, "who_we_are", "Who We Are", {
        "description": "S.N. Homam & Pooja Services, known as Shastrigal, is dedicated to preserving ancient Vedic "
                       "traditions and bringing divine grace to devotees worldwide. We have a team of 50+ members across "
                       "the world who perform Pooja and Homam. We work only with experienced and professional "
                       "Shastrigals. Our services follow the traditions of all four Vedas: Rig, Yajur, Sama and Atharva Veda.",
    }, {}),
    (ABOUT, "checklist_split", "Our Purpose", {
        "description": "Our primary purpose is to preserve the sanctity of Vedic rituals and make them accessible to "
                       "devotees everywhere. Through our online Pooja and Homam services, we strive to:",
        "image_alt": "Vedic priest in a white dhoti with an orange-bordered cloth offering into a homam fire, beside a "
                     "brass kalasam and a pink lotus, inside a golden circular frame",
    }, {"Provide spiritual services globally": {"title": "Provide online pooja services globally"}}),
    (ABOUT, "info_cards", "Our Vedic Principles", {
        "sub_heading": "Our Pooja services are rooted in the timeless wisdom of the Vedas, and our Vedic Priests follow "
                       "traditional Vedic and Hindu rituals.",
    }, {
        "Vedic Tradition": {"image_alt": "Burning logs in a Homam fire pit with brass lamps glowing behind"},
        "Sacred Scriptures": {"image_alt": "Stack of ancient palm-leaf Vedic manuscripts written in Sanskrit script"},
        "Traditional Rituals": {"image_alt": "Lit brass temple lamp glowing in a warm temple setting"},
        "Devotional Commitment": {"image_alt": "Woman in a red and gold saree with her hands folded in prayer"},
    }),
    (ABOUT, "checklist_split", "Our Commitment to Devotees", {
        "description": "We are committed to serving devotees worldwide with dedication and care. Our online services make "
                       "sacred Hindu rituals accessible wherever you are, with guidance and support from experienced "
                       "priests. Every ritual is performed with devotion and sincerity.",
        "image_alt": "Woman with jasmine flowers in her hair praying with folded hands in front of a South Indian temple "
                     "tower at sunset",
    }, {}),
    (ABOUT, "simple_cta", "Stay Connected with Our Tradition", {
        "description": "Let us help you experience the divine through authentic Homam and pooja services.",
        "button_text": "Explore Our Services", "button_link": "/services/",
    }, {}),

    (CONTACT, "contact_cards", "", {"heading": "Shastrigal Contact Details"}, {}),
    (CONTACT, "contact_form", "Schedule a", {
        "description": "Have questions about our Homam or Pooja services? Share your requirements and our team will guide "
                       "you through the next steps.",
        "image_alt": "Vedic priest in a white dhoti offering into a sacred Homam fire in front of a golden floral mandala",
    }, {}),
    (CONTACT, "map", "Visit Our Location", {
        "description": "Visit our Chennai office for in-person guidance on Homam and Pooja services.",
        "sub_heading": "Get directions to Homam & Pooja Services, Madambakkam, Chennai",
        "image_alt": "Map showing Homam & Pooja Services in Madambakkam, Chennai",
    }, {}),
    (CONTACT, "simple_cta", "We're Here to Help You", {
        "description": "Connect with our team for guidance on Homam, Pooja and Vedic priest services, wherever you are.",
        "button_text": "Explore Our Services", "button_link": "/services/",
    }, {}),
]

FAQS = {
    HOME: {
        "after": "reviews",
        "section": {"tag_line": "COMMON QUESTIONS", "heading": "Frequently Asked Questions",
                    "sub_heading": "Answers for devotees who want to book puja online, arrange a pandit or take part in "
                                   "Homam and Pooja from abroad.",
                    "admin_label": "Home – FAQ"},
        "items": [
            ("How can I book an online pooja with Shastrigal?",
             "You can book an online pooja by exploring our Homam and Pooja services and contacting our team by phone, "
             "email or through the Contact Us page. Our team will guide you through the booking process and help arrange "
             "the required ritual with experienced Vedic priests."),
            ("Can I book a Hindu pooja or Homam from the USA, UK or other countries?",
             "Yes. Shastrigal arranges online Homam and Pooja services for devotees worldwide. You can contact our team "
             "from the USA, UK, Canada, Australia, Singapore, Malaysia, UAE or other locations to enquire about your "
             "required ritual."),
            ("Can I book a Vedic priest or pandit online for a Homam or Pooja?",
             "Yes. You can contact Shastrigal to arrange experienced Vedic priests for traditional Homam and Pooja rituals. "
             "Share your requirements with our team, and we will guide you through the available services and booking process."),
            ("What types of Homam and Pooja services does Shastrigal offer?",
             "Shastrigal offers Sri Lakshmi Ganapathi Homam, Maha Ganapathi Homam, Chandi Homam, Varahi Homam, Maha "
             "Sudarshana Homam, traditional Poojas, Parihara Poojas and other Hindu religious ceremonies. Explore our "
             "service pages to learn more about each ritual."),
            ("How much does an online Homam or Pooja cost?",
             "Homam services at Shastrigal start from ₹11,000. The cost may vary depending on the type of Homam or Pooja "
             "and your requirements. Contact our team for pricing details and booking assistance."),
        ],
    },
    CONTACT: {
        "after": "map",
        "section": {"tag_line": "COMMON QUESTIONS", "heading": "Contact FAQs",
                    "sub_heading": "Quick answers for devotees who want to contact Shastrigal, book puja online or "
                                   "arrange Homam and Pooja from abroad.",
                    "admin_label": "Contact – FAQ"},
        "items": [
            ("How can I contact Shastrigal from outside India?",
             "You can contact Shastrigal by calling +91 8825758721 or +91 98415 58766, emailing sesha.sathya@gmail.com, "
             "or submitting the enquiry form. We welcome enquiries from the USA, UK, Canada, Australia, Singapore, "
             "Malaysia, UAE and other countries."),
            ("How can I enquire about Homam or Pooja services?",
             "Choose the Homam or Pooja you are interested in and submit your requirements through our consultation form. "
             "Share your preferred date and contact details so our team can guide you through the next steps."),
            ("What details should I provide when making an enquiry?",
             "Please provide your name, phone number, email address, the Homam or Pooja you require, your preferred date "
             "and country. You can also mention your specific requirements in the message field."),
        ],
    },
}

VIDEO_ALTS = {
    "Varahi Homam": "Varahi Homam video by Shastrigal, a powerful Vedic remedy for protection and prosperity",
    "Maha Sudarshana Homam": "Maha Sudarshana Homam video by Shastrigal to remove negativity and bring peace",
    "Ganapathi Homam": "Ganapathi Homam video by Shastrigal to invoke blessings for new beginnings",
}

SITE = {
    "logo_alt": "Shastrigal Homam & Pooja Service logo, online pooja and Vedic priest services",
    "footer_logo_alt": "Shastrigal logo, online pooja and Vedic priest services",
    "copyright_text": "© 2026 Shastrigal. All Rights Reserved.",
}


def apply(apps, schema_editor):
    Page = apps.get_model("core", "Page")
    Section = apps.get_model("core", "Section")
    SectionItem = apps.get_model("core", "SectionItem")
    HeroSlide = apps.get_model("core", "HeroSlide")
    Video = apps.get_model("core", "Video")
    SiteSettings = apps.get_model("core", "SiteSettings")

    for slug, fields in PAGES.items():
        Page.objects.filter(slug=slug).update(**fields)
    for title, fields in SLIDES.items():
        HeroSlide.objects.filter(title=title).update(**fields)

    for slug, layout, heading, fields, items in SECTIONS:
        section = Section.objects.filter(page__slug=slug, layout=layout, heading=heading).first()
        if not section:
            continue
        if fields:
            Section.objects.filter(pk=section.pk).update(**fields)
        for title, item_fields in items.items():
            SectionItem.objects.filter(section=section, title=title).update(**item_fields)

    for slug, faq in FAQS.items():
        page = Page.objects.filter(slug=slug).first()
        if not page or Section.objects.filter(page=page, layout="faq").exists():
            continue
        before = Section.objects.filter(page=page, layout=faq["after"]).first()
        position = (before.order if before else 0) + 1
        Section.objects.filter(page=page, order__gte=position).exclude(layout="faq").update(order=models_F("order") + 1)
        section = Section.objects.create(page=page, layout="faq", order=position, is_active=True, **faq["section"])
        for n, (question, answer) in enumerate(faq["items"], 1):
            SectionItem.objects.create(section=section, title=question, description=answer, order=n, is_active=True)

    for title, alt in VIDEO_ALTS.items():
        Video.objects.filter(title__startswith=title + " |").update(thumbnail_alt=alt)
    SiteSettings.objects.update(**SITE)


def models_F(name):
    from django.db.models import F
    return F(name)


class Migration(migrations.Migration):
    dependencies = [("core", "0015_alt_text_faq")]
    operations = [migrations.RunPython(apply, migrations.RunPython.noop)]
