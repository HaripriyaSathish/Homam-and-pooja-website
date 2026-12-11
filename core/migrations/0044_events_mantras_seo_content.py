"""Events and Mantras pages: SEO copy from “Shastrigal_Events_Page_SEO_Content” and “Shastrigal_Mantras_SEO_Content” (Dec 2026).

Items marked [CONFIRM] in the documents are left out, worded without promises, or added HIDDEN (Visible = off) so the client
can switch them on after checking:
- Events: no cancellation FAQ (policy not confirmed); no “recording / photos” promise; no extra-name cost promise.
- Mantras: the Friday / Varahi row and “Learn With Shastrigal” (claims about priest checking, the four Vedas and counters)
  are added hidden; no audio section (no recordings yet); the “more mantras are being added” note is left empty.
- The Shiva card line in the document repeats the Ganesha line, so a Shiva line is written in the same style.
Existing text is only replaced while it still holds the old default."""
from django.db import migrations

# ------------------------------------------------------------------ Events
EV_STEPS = [
    ("event", "Choose Your Event", "Pick the event that suits your family and your prayer."),
    ("edit_note", "Share Your Details", "Give us the names, gotra and nakshatra for the sankalpam."),
    ("schedule", "Fix the Time", "We confirm the pooja time and show it in your own time zone."),
    ("smart_display", "Join the Ritual", "Watch the priests perform the pooja and pray along from home."),
    ("volunteer_activism", "Receive the Blessings", "Our team stays in touch and tells you what to expect next."),
]
EV_RECEIVE = [
    ("task_alt", "Booking Confirmation", "A confirmation with your event, date and the details you shared."),
    ("schedule", "Pooja Time in Your Time Zone", "The time is shown in India time and in your local time."),
    ("play_circle", "Live Link or Updates", "Join the ritual live, or receive updates from our team."),
    ("support_agent", "Guidance on What to Prepare",
     "Our team explains the purpose of the pooja and what your family needs to keep ready."),
]
EV_GAPS = [   # (city, standard-time gap from the document, time zone for the live clock)
    ("New York, Toronto (EST)", "10 h 30 min behind India", "America/New_York"),
    ("Los Angeles (PST)", "13 h 30 min behind India", "America/Los_Angeles"),
    ("London (GMT)", "5 h 30 min behind India", "Europe/London"),
    ("Dubai", "1 h 30 min behind India", "Asia/Dubai"),
    ("Singapore, Kuala Lumpur", "2 h 30 min ahead of India", "Asia/Singapore"),
    ("Sydney (AEDT)", "5 h 30 min ahead of India", "Australia/Sydney"),
]
EV_FAQ = [
    ("What are online pooja events at Shastrigal?",
     "Scheduled poojas performed by our Vedic priests for devotees who book a place. You take part live from home and your "
     "name is included in the sankalpam."),
    ("How do I book an online pooja event?",
     "Choose an event, press Book Now, share the names, gotra and nakshatra, and complete the booking. Our team then confirms "
     "the pooja time in your time zone."),
    ("Can I join from outside India?",
     "Yes. We serve devotees in the USA, UK, Canada, Australia, Singapore, Malaysia, UAE and India. The time is shown in India "
     "time and in your local time."),
    ("Do I watch the pooja live?", "You can join the ritual and pray along from home."),
    ("What details do I need to share?",
     "Usually the name of the person praying, the gotra and the nakshatra. If you do not know your gotra, tell our team and "
     "they will guide you."),
    ("Can I add family members?", "Yes. Share the names when you book, and our team will confirm the details with you."),
    ("Where do I see the price and what is included?",
     "Each event page lists both. Use the currency switcher at the top of the site to see the price in your currency."),
    ("What if an event is full or closed?",
     "Leave your details in the Never Miss a Sacred Event form on this page, and we will tell you when the next event opens."),
]
EV_CARD = ("A Vedic priest performs the pooja every day for 48 days for your chosen deity, in your family's name. "
           "Includes Pooja Samagri and Pandit.")

# ------------------------------------------------------------------ Mantras
MN_WHAT = [
    ("graphic_eq", "What Is a Mantra?",
     "A mantra is a sacred sound or phrase that devotees repeat with focus and devotion. Chanting is a way to calm the mind "
     "and draw closer to the divine."),
    ("format_list_numbered", "What Is Ashtothram?",
     "Ashtothram means “108 names”. Each name of the deity is chanted with Om at the beginning and Namah at the end, "
     "honouring one quality of the deity."),
    ("radio_button_checked", "Why 108?",
     "The number 108 is regarded in the Hindu tradition as complete and auspicious. It is also the number of beads on a japa mala."),
]
MN_CARDS = {
    "ganesha-ashtothram-mantra": ("Ganesha Ashtothram Mantra",
        "Explore the 108 names of Lord Ganesha, traditionally chanted to seek blessings for new beginnings and the removal of obstacles."),
    "shiva-ashtothram-mantra": ("Shiva Ashtothram Mantra",
        "Explore the 108 names of Lord Shiva, traditionally chanted by devotees seeking peace, devotion and inner strength."),
    "hanuman-ashtothram-mantra": ("Hanuman Ashtothram Mantra",
        "Read the 108 names of Lord Hanuman, traditionally chanted by devotees seeking courage, strength and devotion."),
    "subramanya-ashtothram-mantra": ("Subramanya Ashtothram Mantra",
        "Explore the 108 names of Lord Subramanya, also known as Murugan and Karthikeya, and learn their significance."),
    "varahi-ashtothram-mantra": ("Varahi Ashtothram Mantra",
        "Discover the 108 names of Goddess Varahi, traditionally associated with strength and protection."),
}
# (day, deity, mantra page, visible)
MN_DAYS = [
    ("Monday", "Lord Shiva", "/mantras/shiva-ashtothram-mantra/", True),
    ("Tuesday", "Lord Hanuman and Lord Subramanya", "/mantras/hanuman-ashtothram-mantra/", True),
    ("Wednesday", "Lord Ganesha", "/mantras/ganesha-ashtothram-mantra/", True),
    ("Friday", "Goddess Varahi", "/mantras/varahi-ashtothram-mantra/", False),   # [CONFIRM] with the priests
]
MN_STEPS = [
    ("shower", "Prepare", "Bathe, wear clean clothes and choose a quiet, clean place."),
    ("emoji_objects", "Light a Lamp", "Light a lamp before the picture or image of the deity."),
    ("spa", "Invoke Lord Ganesha", "Begin with a short prayer to Lord Ganesha, as is traditional before any worship."),
    ("favorite", "State Your Intention", "Quietly name the people you are praying for and your wish."),
    ("format_list_numbered", "Chant the 108 Names",
     "Chant each name with Om and Namah, offering a flower or a few grains of rice with every name if you wish."),
    ("volunteer_activism", "Close With Gratitude", "Offer a prayer of thanks and, if you can, an aarti."),
    ("event_repeat", "Make It a Habit",
     "Even a few names with devotion is a good start. Many devotees chant on the deity's special day."),
]
MN_RITUAL = [
    ("Ganesha Ashtothram", "Ganapathi Homam, offered for a smooth start to new ventures", "View Ganapathi Homams", "/services/?q=ganapathi"),
    ("Varahi Ashtothram", "Varahi Homam, offered for protection and strength", "View Varahi Homam", "/services/varahi-homam/"),
    ("Shiva Ashtothram", "Shiva Homam, performed in devotion to Lord Shiva", "View Shiva Homam", "/services/shiva-homam/"),
    ("Hanuman Ashtothram", "Anjaneya Homam, performed in devotion to Lord Hanuman", "View Anjaneya Homam", "/services/anjaneya-homam/"),
    ("Subramanya Ashtothram", "Subramanya Moola Mantra Homam, performed in devotion to Lord Subramanya",
     "View Subramanya Homam", "/services/subramanya-moola-mantra-homam/"),
]
MN_LEARN = [
    ("workspace_premium", "Guided by Experienced Priests",
     "Every mantra on this page is prepared and checked by experienced Shastrigals."),
    ("menu_book", "Rooted in the Four Vedas",
     "Rig, Yajur, Sama and Atharva traditions guide everything we teach and perform."),
    ("forum", "Ask a Priest", "Unsure about a word, a meaning or a custom? Our team is happy to help."),
]
MN_FAQ = [
    ("What is a mantra?",
     "A mantra is a sacred sound or phrase that devotees repeat with focus and devotion, to calm the mind and draw closer to the divine."),
    ("What does Ashtothram mean?",
     "Ashtothram means “108 names”. Each name of the deity is chanted with Om at the start and Namah at the end."),
    ("Why are there 108 names?",
     "The number 108 is regarded in the Hindu tradition as complete and auspicious. It is also the number of beads on a japa mala."),
    ("Do I need initiation to chant the Ashtothram?",
     "Many devotees chant the 108 names at home with faith and devotion. For some mantras, families follow the guidance of "
     "their guru or tradition. If you are unsure, ask our priests."),
    ("What is the best time to chant?",
     "Many devotees chant in the morning after a bath, or at dusk. Follow your family's custom, and choose a time you can keep."),
    ("How many times should I chant?",
     "Chanting the 108 names once is a full recitation. Some devotees chant daily, others on the deity's special day."),
    ("Can I chant if I do not know Sanskrit?",
     "Yes. Each mantra page shows the names in English, Tamil and Hindi, so you can follow the script that is easiest for you. "
     "Our priests are happy to help with pronunciation."),
    ("Does chanting replace a homam or pooja?",
     "Chanting is a personal practice. A homam or pooja is a ritual performed by priests in your family's name. Many families do both."),
    ("Where can I read Ashtothram mantras online?",
     "You can explore the Ganesha, Shiva, Hanuman, Subramanya and Varahi Ashtothram mantras on Shastrigal. Read the sacred "
     "names, understand their meanings and follow the available chanting guidance."),
]


def forward(apps, schema_editor):
    Page = apps.get_model("core", "Page")
    Section = apps.get_model("core", "Section")
    Item = apps.get_model("core", "SectionItem")
    Event = apps.get_model("core", "Event")
    Mantra = apps.get_model("core", "Mantra")

    def maker(page):
        def make(order, layout, items=(), active=True, **kw):
            if Section.objects.filter(page=page, layout=layout).exists():
                return
            s = Section.objects.create(page=page, layout=layout, order=order, is_active=active, **kw)
            for n, it in enumerate(items, 1):
                it.setdefault("is_active", True)
                Item.objects.create(section=s, order=n * 10, **it)
        return make

    def closing(page, order, heading, text):
        cta = Section.objects.filter(page=page, layout="simple_cta").first()
        if not cta:
            cta = Section(page=page, layout="simple_cta", is_active=True, heading="")
        if cta.heading in ("", "Need Assistance?"):
            cta.heading, cta.description, cta.sub_heading = heading, text, ""
        cta.order = order
        cta.button_text = cta.button_text or "Contact Us"
        cta.button_link = cta.button_link or "/contact/"
        cta.button2_text = cta.button2_text or "Chat on WhatsApp"
        cta.button2_link = cta.button2_link or "whatsapp"
        cta.save()

    # ---------------- Events
    page = Page.objects.filter(slug="events").first()
    if page:
        if page.banner_title in ("", "Upcoming Events"):
            page.banner_title = "Online Pooja Events"
            page.banner_highlight = "for Devotees Worldwide"
        if page.banner_subtitle in ("", "Join our divine events and experience the blessings of the Almighty"):
            page.banner_subtitle = ("Stay connected to your traditions wherever you live. Participate in traditional Hindu pooja "
                                    "events performed by experienced Vedic priests in India. Book online and join anywhere in the world.")
        page.banner_button_text = page.banner_button_text or "Browse Upcoming Events"
        page.banner_button_link = page.banner_button_link or "#events"
        page.banner_button2_text = page.banner_button2_text or "Ask Us on WhatsApp"
        page.banner_button2_link = page.banner_button2_link or "whatsapp"
        page.banner_image_alt = page.banner_image_alt or "Priest performing a pooja before a decorated temple deity with brass lamps"
        page.meta_title = page.meta_title or "Online Pooja Events with Vedic Priests | Shastrigal"
        page.meta_description = page.meta_description or (
            "Book online Hindu pooja events performed by experienced Vedic priests. Join sacred rituals from the USA, UK, "
            "Canada, Australia, Singapore, Malaysia and UAE.")
        page.save()
        make = maker(page)
        make(10, "ev_featured", tag_line="Book Your Place", heading="Featured Online Pooja Event")
        make(20, "ev_open", tag_line="Open for Booking", heading="Online Pooja Events Open for Booking",
             sub_heading="Choose your event, share your details and take part live. Every event page shows the date, what is "
                         "included and the price in your currency.",
             extra_text="Our next event will be announced soon. Leave your details below and we will let you know the moment "
                        "booking opens.",
             button_text="Notify Me", button_link="#notify")
        make(30, "ev_steps", [dict(icon=i, title=t, description=d) for i, t, d in EV_STEPS],
             tag_line="Simple Steps", heading="How to Book an Online Pooja Event",
             sub_heading="Five simple steps, the same for every event.",
             button_text="Browse Events", button_link="#events")
        make(40, "ev_receive", [dict(icon=i, title=t, description=d) for i, t, d in EV_RECEIVE],
             tag_line="Peace of Mind", heading="How You Will Know Your Pooja Is Offered",
             sub_heading="Distance should never leave you wondering. This is what every booking gives you.")
        make(50, "ev_time", [dict(title=t, description=d, value=z) for t, d, z in EV_GAPS],
             tag_line="Your Time Zone", heading="Join Online Pooja Events from Anywhere in the World",
             description="Living far from India does not mean living far from your traditions. Our priests perform the pooja "
                         "and you take part live, in your own time zone. We serve devotees in the USA, UK, Canada, Australia, "
                         "Singapore, Malaysia, UAE and India, including Arizona, California, Chicago, Florida, Los Angeles, "
                         "Miami, Michigan, New Jersey, New York and Texas.",
             extra_text="Gaps change when daylight saving starts or ends. We always confirm the time in your local time zone.",
             button_text="See All Locations", button_link="/locations/")
        make(60, "ev_notify", heading="Never Miss a Sacred Event",
             description="Be the first to know when we open bookings for our next online pooja event. Leave your details and "
                         "we will message you.",
             button_text="Notify Me About New Events")
        make(70, "faq", [dict(title=q, description=a) for q, a in EV_FAQ],
             heading="Online Pooja Events: Your Questions Answered")
        closing(page, 80, "Have a Question Before You Book?",
                "Talk to our team. We will help you choose the right event and complete your booking, wherever you live.")
    for e in Event.objects.filter(slug__startswith="48-days-of-divine-worship", card_text=""):
        e.card_text = EV_CARD
        e.save(update_fields=["card_text"])

    # ---------------- Mantras
    page = Page.objects.filter(slug="mantras").first()
    if page:
        if page.banner_title in ("", "Divine Mantras"):
            page.banner_title = "Divine Mantras:"
            page.banner_highlight = "Sacred Chants to Deepen Your Devotion"
        if page.banner_subtitle in ("", "Explore sacred mantras dedicated to powerful deities and embrace the wisdom of devotional chanting."):
            page.banner_subtitle = ("Discover the Ashtothram, the 108 sacred names of the deities, with their meaning and guidance "
                                    "on how to chant them. Learn, listen and chant along, with the blessings of Shastrigal's "
                                    "Vedic tradition.")
        page.banner_button_text = page.banner_button_text or "Explore the Mantras"
        page.banner_button_link = page.banner_button_link or "#mantra-library"
        page.banner_button2_text = page.banner_button2_text or "Ask a Shastrigal"
        page.banner_button2_link = page.banner_button2_link or "whatsapp"
        page.meta_title = page.meta_title or "Ashtothram Mantras | 108 Names & Meaning | Shastrigal"
        page.meta_description = page.meta_description or (
            "Learn sacred Ashtothram mantras of Ganesha, Shiva, Hanuman, Subramanya and Varahi, with meaning and guidance on "
            "how to chant, from Shastrigal's Vedic priests.")
        page.save()
        make = maker(page)
        make(10, "mn_basics", [dict(icon=i, title=t, description=d) for i, t, d in MN_WHAT],
             tag_line="Mantra Basics", heading="Understanding Mantras and Ashtothram",
             sub_heading="Learn about Hindu mantras and the significance of Ashtothram chanting through these simple explanations.")
        make(20, "mn_library", tag_line="108 Sacred Names", heading="Our Mantra Library",
             sub_heading="Choose a deity to read the mantra, understand its meaning and learn how to chant it.")
        make(30, "mn_days", [dict(title=d, description=g, link=l, is_active=v) for d, g, l, v in MN_DAYS],
             tag_line="Sacred Days", heading="Chant by Day of the Week",
             sub_heading="Explore the traditional days associated with Hindu deity worship and the Ashtothram mantras featured on this page.",
             extra_text="Family traditions differ. Follow the days your own family and guru follow, and ask our priests if you are unsure.")
        make(40, "mn_steps", [dict(icon=i, title=t, description=d) for i, t, d in MN_STEPS],
             tag_line="At Home", heading="How to Chant at Home",
             sub_heading="Learn how to chant Ashtothram at home with these simple steps. Prepare a peaceful space and follow your "
                         "family's worship traditions.")
        make(50, "mn_ritual", [dict(title=t, description=d, button_text=b, link=l) for t, d, b, l in MN_RITUAL],
             tag_line="Go Further", heading="From Chanting to Ritual",
             sub_heading="Ashtothram chanting is a personal devotional practice. If you wish to arrange a traditional Homam or "
                         "Pooja performed by Vedic priests, explore the related rituals offered by Shastrigal.")
        make(60, "mn_learn", [dict(icon=i, title=t, description=d) for i, t, d in MN_LEARN], active=False,
             admin_label="Mantras – Learn With Shastrigal (switch on after the priests confirm)",
             tag_line="Our Tradition", heading="Learn With Shastrigal")
        make(70, "faq", [dict(title=q, description=a) for q, a in MN_FAQ], heading="Frequently Asked Questions")
        closing(page, 80, "Need Guidance on Your Practice?",
                "Our priests are happy to help with pronunciation, meaning or choosing a ritual to go with your chanting. "
                "Reach out, and we will guide you.")
    for slug, (_name, line) in MN_CARDS.items():
        Mantra.objects.filter(slug=slug, card_text="").update(card_text=line)


class Migration(migrations.Migration):
    dependencies = [("core", "0043_events_mantras_seo_layouts")]
    operations = [migrations.RunPython(forward, migrations.RunPython.noop)]
