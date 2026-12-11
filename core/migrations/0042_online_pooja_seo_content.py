"""Online Pooja page: SEO copy from “Shastrigal_Online_Pooja_SEO_Content” (Dec 2026), with an international focus.
Items marked [CONFIRM] in the document are left out or worded without promises (no recording/photos promise;
Prasadam follows the client's answer: courier within India, divine blessings for families abroad).
Also: Blog leaves the top menu (it stays in the footer). Existing text is only replaced while it still holds the old default."""
from django.db import migrations

WHAT = [
    ("local_fire_department", "The Same Vedic Ritual",
     "Our priests follow the same Vedic procedure, mantras and offerings as in any ritual, whether you are present or far away."),
    ("family_restroom", "Your Sankalpam, In Your Name",
     "The priest states your family's names and your intention at the start, so the ritual is offered for you."),
    ("smart_display", "You Take Part Live",
     "Join by video, watch each step and offer your own prayers alongside the priests."),
]
STEPS = [
    ("temple_hindu", "Choose Your Ritual",
     "Browse the available online homams and poojas, select the ritual you need and choose the number of pandits."),
    ("edit_calendar", "Share Your Details",
     "Share the names of your family members, gotra and nakshatra, if known, along with the intention for the ritual."),
    ("schedule", "Confirm the Details and Time",
     "Our team reviews the details with you and shares the confirmed muhurtham in your local time."),
    ("smart_display", "Join the Ritual Live",
     "Use the video link provided by our team to watch the ritual, hear your sankalpam and join the prayers."),
    ("volunteer_activism", "Receive the Blessings",
     "Our team will guide you through the next steps after the ritual. Contact us if you need any further assistance."),
]
RECEIVE = [
    ("play_circle", "A Live Video Link",
     "Receive a video link before the muhurtham so you can join and watch your pooja or homam live."),
    ("family_restroom", "Your Sankalpam in Your Name",
     "Our priest includes your family's names and intention in the sankalpam at the beginning of the ritual."),
    ("support_agent", "Guidance From Our Team",
     "Our team guides you through the booking process and explains how to prepare for your online pooja."),
    ("volunteer_activism", "Prasadam and Blessings",
     "Within India, Prasadam can be couriered to you. Families outside India receive the divine blessings of the ritual "
     "performed in their names."),
]
ABROAD = ("Times are confirmed in your own time zone, so there is no need to work out the difference.\n"
          "Prices can be shown in US Dollars, British Pounds or Singapore Dollars with the currency selector at the top of the page.\n"
          "Message us on WhatsApp from any country.")
PREPARE = [
    ("cottage", "A Quiet, Clean Space", "Choose a clean and peaceful place at home where you can participate without interruptions."),
    ("language", "A Good Connection", "Check your phone or laptop and internet connection before the scheduled muhurtham."),
    ("local_florist", "A Lamp and Flowers", "Keep a lamp and flowers ready if you wish to make offerings while participating in the ritual."),
    ("family_restroom", "Family Names", "Keep the names, gotra and nakshatra shared during booking ready for reference."),
    ("self_improvement", "Clean Clothes", "Bathe and wear clean, traditional or comfortable clothing for the ritual."),
    ("auto_awesome", "Other Items", "Our team will inform you about any additional items you may need for your selected ritual."),
]
COMPARE = [
    ("How you take part", "Join the ritual live through a video link from wherever you are.",
     "Be physically present at the ritual location."),
    ("Best when", "You live far away or cannot travel to the ritual location.",
     "You are in a location served by Shastrigal and wish to attend in person."),
    ("Your sankalpam", "Our priest performs the sankalpam in your family's name.",
     "Our priest performs the sankalpam in your family's name."),
    ("Planning", "Our team confirms the ritual details and muhurtham with you.",
     "Our team helps coordinate the ritual arrangements and location with you."),
]
FAQ = [
    ("What is an online pooja?",
     "An online pooja is a Homam or Pooja performed by our experienced priests in your family's name, while you participate "
     "live through video from wherever you are."),
    ("Is an online pooja as meaningful as one performed in person?",
     "Our priests follow the Vedic procedures for the selected ritual, and the sankalpam is performed in your family's name. "
     "You can participate in the prayers remotely and follow the ritual live."),
    ("How do I take part in an online pooja?",
     "After booking, our team shares the video link and confirms the muhurtham. Join using your phone or laptop at the "
     "scheduled time to watch the ritual and participate in the prayers."),
    ("What details do I need to share for an online pooja?",
     "You may need to share the names of the family members, gotra and nakshatra, if known, along with your intention for "
     "the ritual. Our team will guide you through the details required for your selected pooja."),
    ("Do I need to be awake at an odd hour?",
     "The ritual timing depends on the muhurtham and the selected pooja. Our team confirms the scheduled time in your local "
     "time zone so you can plan accordingly."),
    ("Can I add other family members?",
     "Yes. Share the names of the family members you wish to include during booking. Our team will guide you through the "
     "details required for the sankalpam."),
    ("Will I receive a recording, photos or prasad?",
     "Prasadam can be couriered within India. Families outside India receive the divine blessings of the ritual performed in "
     "their names. Please ask our team when booking about photos or a recording for your selected ritual."),
    ("Can I book a ritual for my parents or family in another place?",
     "Yes. You can enquire about booking a Homam or Pooja for family members at another location. Share their details with "
     "our team so we can guide you through the arrangements."),
    ("How do I pay from abroad?",
     "Contact our team for information about the available payment methods and arrangements for international bookings. "
     "You can also view our prices in US Dollars, British Pounds or Singapore Dollars with the currency selector at the top of the page."),
    ("What if I would like to be present in person?",
     "Shastrigal also offers in-person Homam and Pooja services in the locations it serves. Visit our Services and Locations "
     "pages to explore the available options."),
]


def forward(apps, schema_editor):
    Page = apps.get_model("core", "Page")
    Section = apps.get_model("core", "Section")
    Item = apps.get_model("core", "SectionItem")

    Page.objects.filter(slug="blog").update(show_in_menu=False, show_in_footer=True)

    page = Page.objects.filter(slug="online-pooja").first()
    if not page:
        return
    if page.banner_title in ("", "Online Pooja"):
        page.banner_title = "Online Pooja:"
        page.banner_highlight = "Join Sacred Rituals From Wherever You Are"
    if page.banner_subtitle in ("", "Explore our online pooja offerings and choose the rituals you wish to perform."):
        page.banner_subtitle = ("Experienced Shastrigal priests perform your homam or pooja in your family's name, and you "
                                "take part live. Choose a ritual, and let the sacred fire reach you, wherever you live.")
    page.banner_tag = page.banner_tag or "Join Live From Any Country"
    page.banner_button_text = page.banner_button_text or "Browse Online Poojas"
    page.banner_button_link = page.banner_button_link or "#online-poojas"
    page.banner_button2_text = page.banner_button2_text or "Ask Our Team"
    page.banner_button2_link = page.banner_button2_link or "whatsapp"
    page.banner_image_alt = "Blazing homam fire with sacred flames rising in a temple setting"
    page.meta_title = page.meta_title or "Online Pooja | Join Sacred Rituals From Anywhere | Shastrigal"
    if page.meta_description in ("", "Book online poojas and homams performed live by experienced Vedic priests. Search, filter by category and add to cart."):
        page.meta_description = ("Book an online homam or pooja performed by experienced Shastrigal priests. Your sankalpam is "
                                 "taken in your name, and you join live from wherever you are.")
    page.save()

    def make(order, layout, items=(), **kw):
        if Section.objects.filter(page=page, layout=layout).exists():
            return
        s = Section.objects.create(page=page, layout=layout, order=order, is_active=True, **kw)
        for n, it in enumerate(items, 1):
            Item.objects.create(section=s, order=n * 10, is_active=True, **it)

    make(10, "op_what", [dict(icon=i, title=t, description=d) for i, t, d in WHAT],
         tag_line="Online Pooja Explained", heading="What Is an Online Pooja?",
         sub_heading="An online pooja is the same Vedic ritual, performed by our priests, with you taking part from a distance. "
                     "Here is what that means.")
    make(20, "op_steps", [dict(icon=i, title=t, description=d) for i, t, d in STEPS],
         tag_line="Simple Steps", heading="How Your Online Pooja Works",
         sub_heading="From choosing your ritual to receiving the blessings, our team is with you at every step, in your time zone.")
    make(30, "op_grid", tag_line="Online Homams & Poojas", heading="Choose Your Online Pooja",
         sub_heading="Every ritual below can be performed with you taking part online. Search by name or choose a category to "
                     "find the right one for your family.",
         extra_text="Contact us for your price.")
    make(40, "op_receive", [dict(icon=i, title=t, description=d) for i, t, d in RECEIVE],
         tag_line="Clear & Simple", heading="What You Will Receive",
         sub_heading="Know what to expect when you book an online pooja with Shastrigal.",
         extra_text="For Families Outside India", description=ABROAD)
    make(50, "op_time", tag_line="Plan Around Your Time Zone", heading="Find Your Time",
         description="Our ritual timings are based on the muhurtham in India. We confirm the scheduled time in your local time "
                     "zone so you can plan and join your online pooja without confusion. Visit our Locations page to "
                     "understand the time difference between India and your city.",
         button_text="Check Time in Your City", button_link="/locations/#time-zones")
    make(60, "op_prepare", [dict(icon=i, title=t, description=d) for i, t, d in PREPARE],
         tag_line="Before the Muhurtham", heading="Prepare for Your Online Pooja",
         sub_heading="A little preparation helps you take part in your online pooja with a calm mind. Follow these simple steps "
                     "before the muhurtham.")
    make(70, "op_compare", [dict(title=t, description=f"{o}\n{p}") for t, o, p in COMPARE],
         tag_line="Your Choice", heading="Online or In Person: Which Is Right for You?",
         sub_heading="Shastrigal offers online and in-person Homam and Pooja services. Choose the way that best suits your "
                     "location and preference.",
         button_text="See In-Person Services", button_link="/services/?mode=offline",
         button2_text="See Where We Serve", button2_link="/locations/")
    make(80, "op_events", tag_line="Sacred Occasions", heading="Join Our Online Pooja Events",
         description="Take part in special online pooja events organised around sacred occasions and devotional observances. "
                     "Explore upcoming events and join worship dedicated to your favourite deity from wherever you are.",
         button_text="See Upcoming Events", button_link="/events/")
    make(90, "faq", [dict(title=q, description=a) for q, a in FAQ], heading="Frequently Asked Questions")

    cta = Section.objects.filter(page=page, layout="simple_cta").first()
    if cta:
        if cta.heading in ("", "Need Assistance?"):
            cta.heading = "Your Pooja, Wherever You Are"
            cta.description = ("Planning an online Homam or Pooja? Tell us about your occasion, and our team will help you choose "
                               "a suitable ritual, understand the arrangements and confirm the muhurtham in your local time.")
            cta.sub_heading = ""
        cta.order = 100
        cta.button_text = cta.button_text or "Contact Us"
        cta.button_link = cta.button_link or "/contact/"
        cta.button2_text = cta.button2_text or "Chat on WhatsApp"
        cta.button2_link = cta.button2_link or "whatsapp"
        cta.save()


class Migration(migrations.Migration):
    dependencies = [("core", "0041_online_pooja_layouts")]
    operations = [migrations.RunPython(forward, migrations.RunPython.noop)]
