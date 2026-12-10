"""About Us SEO content (client document, December 2026) – written for overseas devotees.

Kept in line with the client's review: figures the client has not confirmed yet are added but switched OFF
(admin → Page Sections):
  * “About – Counters” strip (uses the Home counter numbers + 50+ priests + 4 Vedas) – section not visible;
  * “50+ Vedic priests” / “4 Vedas” counters and the “Rooted in All Four Vedas” / “A Team of 50+” priest cards –
    items not visible. Tick “Visible” once the client confirms them.
Optional items marked [CONFIRM] in the document (priest profile cards, recording / prasadam step) are left out.
"""
from django.db import migrations

HOMAM_LINK = "/services/?category=homam"

HERO_SUBTITLE = ("Experienced Vedic priests. Authentic rituals. A tradition that travels across borders. Shastrigal connects "
                 "families worldwide with sacred Homam and Pooja services, performed with devotion and respect for Vedic "
                 "traditions.")
WHO = ("Shastrigal is a dedicated team of experienced Vedic priests bringing traditional Homam and Pooja services to "
       "families worldwide.\n\n"
       "Every ritual is performed with devotion and follows established Vedic practices, connecting families to their "
       "spiritual traditions wherever they live.")
PURPOSE_INTRO = ("We exist to protect the sanctity of Vedic rituals and make them reachable for devotees everywhere. "
                 "Three ideas guide our work.")
PURPOSE_CARDS = [
    ("Our Mission", "flag", "To perform Vedic Homam and Pooja services with authenticity and devotion, and to make them simple "
                            "to access for families anywhere in the world."),
    ("Our Vision", "visibility", "A world where no devotee feels too far from tradition, and every family can take part in "
                                 "sacred rituals, whatever the distance."),
    ("Our Values", "favorite", "Authenticity in every mantra. Devotion in every offering. Accessibility for every family. "
                               "Trust in every promise."),
]
PRINCIPLES = {
    "Vedic Tradition": "Every Homam follows traditional Vedic procedures, from the sacred fire to the final offering.",
    "Sacred Scriptures": "Mantras are chanted as the Vedas prescribe, with careful pronunciation and rhythm.",
    "Traditional Rituals": "Every ritual follows its prescribed sequence, from Sankalpam to the final offering.",
    "Devotional Commitment": "We perform every ritual as if it were for our own family, with sincerity and discipline.",
}
WORLD_TEXT = ("Shastrigal is built for families living far from home. Our devotees join from the USA, UK, Canada, Australia, "
              "Singapore, Malaysia, the UAE and India. In the USA we serve devotees in Arizona, California, Chicago, "
              "Florida, Los Angeles, Miami, Michigan, New Jersey, New York and more.\n\n"
              "Wherever you are, we coordinate the ritual timing with your local time zone, helping you participate in "
              "this sacred occasion from the comfort of your home.")
COUNTRIES = ["USA", "United Kingdom", "Canada", "Australia", "Singapore", "Malaysia", "UAE", "India"]
PRIESTS_INTRO = ("Our pooja pandit services are only as strong as the priests behind them. Every Shastrigal in our team is "
                 "experienced, professional and trained in Vedic chanting and ritual procedure.")
# (title, icon, text, visible) – the two unconfirmed claims are added hidden, with neutral cards shown instead
PRIEST_POINTS = [
    ("Experienced and Professional", "workspace_premium",
     "We work only with experienced Shastrigals. Every ritual is entrusted to experienced priests with knowledge of "
     "traditional Vedic practices.", True),
    ("Rooted in All Four Vedas", "menu_book",
     "Our rituals follow the traditions of the Rig, Yajur, Sama and Atharva Vedas.", False),
    ("Vedic Chanting & Procedure", "menu_book",
     "Mantras are chanted with careful pronunciation, and every ritual follows its prescribed procedure.", True),
    ("A Team of 50+ Across the World", "groups",
     "A wide team means more choice of priests and more flexibility in timing for devotees in different time zones.", False),
    ("Timing for Every Time Zone", "schedule",
     "We fix the ritual time to suit your local time, so families abroad can join live from home.", True),
    ("Guidance at Every Step", "support_agent",
     "Our team explains the purpose of each pooja, what the family needs to prepare and what to expect.", True),
]
HOW_INTRO = "Taking part from abroad is simple. Here is what happens from your first click to the final blessing."
HOW_STEPS = [
    ("Choose Your Ritual", "Browse our Homam and Pooja pages, pick the ritual that suits your family's need and select "
                           "the number of pandits."),
    ("Share Your Details", "Give us the names, gotra and nakshatra for the sankalpam, so the ritual is offered in your "
                           "family's name."),
    ("Fix the Time", "We confirm the muhurtham and share it in your local time zone, so you know exactly when to join."),
    ("Join the Ritual Live", "Watch the priests perform the homam or pooja over video, chant along and offer your prayers "
                             "from home."),
    ("Receive the Blessings", "After the ritual, our team stays in touch to answer questions and help you plan your next pooja."),
]
COUNTER_EXTRAS = [("Vedic Priests Across the World", "50+", "groups"), ("Rig, Yajur, Sama and Atharva", "4 Vedas", "menu_book")]


def forwards(apps, schema_editor):
    Page = apps.get_model("core", "Page")
    Section = apps.get_model("core", "Section")
    SectionItem = apps.get_model("core", "SectionItem")
    SiteSettings = apps.get_model("core", "SiteSettings")

    page = Page.objects.filter(slug="about").first()
    if not page:
        return
    page.banner_subtitle = HERO_SUBTITLE
    page.banner_button_text, page.banner_button_link = "Explore Our Homams", HOMAM_LINK
    page.banner_image_alt = ("Vedic priest offering ghee with a ladle into a blazing homam fire between tall brass lamps "
                             "in a temple hall")
    page.meta_title = "About Shastrigal | Authentic Vedic Pooja Services"
    page.meta_description = ("Discover ancient Vedic traditions and experience the spiritual significance of sacred Homam, "
                             "divine blessings and authentic rituals for devotees worldwide.")
    page.save()

    secs = {s.layout + ":" + s.heading: s for s in Section.objects.filter(page=page)}
    order = {"stats": 1, "who_we_are": 2, "purpose": 3, "info_cards": 4, "world": 5, "priests": 6, "how": 7,
             "commitment": 8, "simple_cta": 9}

    # counters strip – hidden until the client confirms the figures
    if not Section.objects.filter(page=page, layout="stats").exists():
        home = Section.objects.filter(page__slug="home", layout="stats").first()
        st = Section.objects.create(page=page, layout="stats", order=order["stats"], is_active=False,
                                    admin_label="About – Counters (shows the Home counter numbers + these extras)",
                                    sub_heading="Rated Excellent by devotees on Google, from 30 reviews.",
                                    background_image=home.background_image.name if home else "")
        for i, (title, value, icon) in enumerate(COUNTER_EXTRAS, 1):
            SectionItem.objects.create(section=st, order=10 + i, title=title, value=value, icon=icon, is_active=False)

    who = secs.get("who_we_are:Who We Are")
    if who:
        who.description, who.order = WHO, order["who_we_are"]
        who.save()

    purpose = secs.get("checklist_split:Our Purpose")
    if purpose:
        purpose.heading = "Our Purpose: Tradition Within Everyone's Reach"
        purpose.description, purpose.order = PURPOSE_INTRO, order["purpose"]
        purpose.save()
        purpose.items.all().delete()
        for i, (title, icon, text) in enumerate(PURPOSE_CARDS, 1):
            SectionItem.objects.create(section=purpose, order=i, title=title, icon=icon, description=text)

    principles = secs.get("info_cards:Our Vedic Principles")
    if principles:
        principles.order = order["info_cards"]
        principles.save()
        for item in principles.items.all():
            if item.title in PRINCIPLES:
                item.description = PRINCIPLES[item.title]
                item.save()

    if not Section.objects.filter(page=page, heading="Serving Devotees Across the World").exists():
        world = Section.objects.create(
            page=page, layout="checklist_split", order=order["world"], heading="Serving Devotees Across the World",
            description=WORLD_TEXT, image="sections/globe_banner.webp", image_position="right",
            image_alt="Golden globe with brass lamp and flowers representing Shastrigal online pooja services worldwide",
            button_text="See All Locations", button_link="/locations/", admin_label="About – Serving Devotees Worldwide")
        for i, c in enumerate(COUNTRIES, 1):
            SectionItem.objects.create(section=world, order=i, title=c, icon="public")

    if not Section.objects.filter(page=page, heading="The Shastrigals Behind Every Ritual").exists():
        pr = Section.objects.create(
            page=page, layout="feature_boxes", order=order["priests"], heading="The Shastrigals Behind Every Ritual",
            description=PRIESTS_INTRO, image="sections/priests_circle.webp",
            image_alt="Shastrigal priest in traditional attire chanting mantras beside a homam fire",
            admin_label="About – Our Priests (two cards hidden until confirmed)")
        for i, (title, icon, text, visible) in enumerate(PRIEST_POINTS, 1):
            SectionItem.objects.create(section=pr, order=i, title=title, icon=icon, description=text, is_active=visible)

    if not Section.objects.filter(page=page, layout="process_steps").exists():
        how = Section.objects.create(
            page=page, layout="process_steps", order=order["how"], heading="How Your Online Homam & Pooja Works",
            description=HOW_INTRO, button_text="Book a Homam", button_link=HOMAM_LINK,
            admin_label="About – How Online Homam & Pooja Works")
        for i, (title, text) in enumerate(HOW_STEPS, 1):
            SectionItem.objects.create(section=how, order=i, title=title, description=text)

    commitment = secs.get("checklist_split:Our Commitment to Devotees")
    if commitment:
        commitment.order = order["commitment"]
        commitment.save()
    cta = Section.objects.filter(page=page, layout="simple_cta").first()
    if cta:
        cta.order, cta.button_text, cta.button_link = order["simple_cta"], "Explore Our Services", "/services/"
        cta.save()

    SiteSettings.objects.filter(copyright_text__contains="2024").update(copyright_text="© 2026 Shastrigal. All Rights Reserved.")


class Migration(migrations.Migration):
    dependencies = [("core", "0027_page_banner_button")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
