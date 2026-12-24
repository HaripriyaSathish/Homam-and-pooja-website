from decimal import Decimal
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class TimeStamped(models.Model):
    created_at = models.DateTimeField("Created on", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        abstract = True


ICON_CHOICES = [
    # Google Material Symbols (same icon set as the Figma design)
    ("local_fire_department", "Fire / Homam"),
    ("temple_buddhist", "Pooja shrine"),
    ("temple_hindu", "Hindu temple / Gopuram"),
    ("spa", "Lotus / Vedic practice"),
    ("checkroom", "Clothes"),
    ("wifi", "Internet / Wi-Fi"),
    ("badge", "Name card / Details"),
    ("event", "Date"),
    ("shopping_cart", "Cart / Book"),
    ("edit_note", "Write details"),
    ("groups", "Priests / Group"),
    ("person", "Priest / Person"),
    ("storefront", "Online services"),
    ("public", "Worldwide / Globe"),
    ("language", "Online access"),
    ("support_agent", "Devotee support"),
    ("smart_display", "Online pooja / Video"),
    ("play_circle", "Play video"),
    ("self_improvement", "Meditation / Devotion"),
    ("volunteer_activism", "Care / Offering"),
    ("menu_book", "Scriptures"),
    ("auto_stories", "Sacred texts"),
    ("verified", "Verified / Trusted"),
    ("workspace_premium", "Premium / Authentic"),
    ("favorite", "Devotion / Heart"),
    ("star", "Star"),
    ("wb_sunny", "Sun"),
    ("dark_mode", "Moon"),
    ("brightness_7", "Navagraha / Planets"),
    ("auto_awesome", "Sparkle / Blessings"),
    ("diamond", "Prosperity"),
    ("event_available", "Calendar / Booking"),
    ("schedule", "Time"),
    ("check_circle", "Tick"),
    ("location_on", "Location"),
    ("call", "Phone"),
    ("mail", "Email"),
    ("payments", "Payment"),
    ("currency_rupee", "Rupee"),
    ("notifications", "Bell"),
    ("celebration", "Celebration / Ceremony"),
    ("family_restroom", "Family"),
    ("home", "Home / Griha"),
    ("psychology_alt", "Astrology / Guidance"),
    ("water_drop", "Abhishekam"),
    ("pregnant_woman", "Pregnancy / Child"),
    ("child_care", "Baby / Child"),
    ("face", "Child face / Naming"),
    ("import_contacts", "Education / Book"),
    ("diversity_3", "Wedding / Couple"),
    ("cottage", "House"),
    ("landscape", "Land / Bhoomi"),
    ("restaurant", "Hotel / Food"),
    ("calendar_month", "Calendar / Monthly"),
    ("edit_calendar", "Monthly schedule"),
    ("account_balance", "Temple pillars / Kumbabhishekam"),
    ("emoji_objects", "Lamp / Pooja"),
    ("synagogue", "Shrine / Japam"),
    ("local_florist", "Flower / Navaratri"),
]


# ---------------------------------------------------------------- Site settings
TRANSLATE_LANGUAGES = ("en,ta,hi,te,kn,ml,mr,gu,bn,pa,ur,ne,si,ms,id,th,vi,zh-CN,zh-TW,ja,ko,ar,fa,iw,tr,ru,uk,pl,de,fr,es,"
                       "pt,it,nl,sv,no,da,fi,el,cs,hu,ro,bg,sr,hr,sk,sl,af,sw,zu,tl")


class SiteSettings(models.Model):
    """One row only: logo, contact details, social links, footer text."""

    site_name = models.CharField("Website name", max_length=120, default="Homam & Pooja Services")
    tagline = models.CharField("Tagline", max_length=200, blank=True, default="Vedic Wisdom… Divine Blessings…")
    logo = models.ImageField("Header logo", upload_to="site/", blank=True,
                             help_text="Shown in the top menu bar. Wide PNG/WebP works best (about 600×200).")
    footer_logo = models.ImageField("Footer logo", upload_to="site/", blank=True,
                                    help_text="Shown in the footer and on location pages. Leave empty to reuse the header logo.")
    logo_alt = models.CharField("Header logo description (alt text)", max_length=200, blank=True)
    footer_logo_alt = models.CharField("Footer logo description (alt text)", max_length=200, blank=True)
    favicon = models.ImageField("Browser tab icon (favicon)", upload_to="site/", blank=True)
    word_ist = models.TextField("Top bar – India clock label", max_length=20, default="IST", blank=True)
    word_ist_hint = models.TextField("Top bar – India clock tooltip", default="Indian Standard Time (IST)", blank=True)
    word_local = models.TextField("Top bar – your-time clock label", max_length=30, default="Local", blank=True)
    word_local_hint = models.TextField("Top bar – your-time clock tooltip", default="Your local time", blank=True)
    word_currency = models.TextField("Top bar – currency box tooltip", default="Show prices in", blank=True)
    word_fx_note = models.TextField("Top bar – note under prices in other currencies", default="Prices in {currency} are approximate. Payment is charged in Indian Rupees (₹)", blank=True)
    word_fx_cards = models.TextField("…its ending when international cards are on", default=" – international cards are accepted", blank=True)
    word_menu = models.TextField("Phone menu – heading", max_length=30, default="Menu", blank=True)
    word_menu_sub = models.TextField("Phone menu – line under the heading", default="Vedic Homam & Pooja", blank=True)
    word_open_menu = models.TextField("Phone menu – button tooltip", default="Open menu", blank=True)
    word_cart = models.TextField("Menu – Cart link", max_length=30, default="Cart", blank=True)
    word_call = models.TextField("“Call Us” buttons", max_length=30, default="Call Us", blank=True)
    word_whatsapp = models.TextField("Phone menu – WhatsApp button", max_length=30, default="WhatsApp", blank=True)
    word_chat = models.TextField("Round WhatsApp button – tooltip", default="Chat on WhatsApp", blank=True)
    word_call_hint = models.TextField("Round call button – tooltip", default="Call us", blank=True)
    word_back_top = models.TextField("Back-to-top button – tooltip", default="Back to top", blank=True)
    word_breadcrumb = models.TextField("Path under each banner – name read aloud", default="Breadcrumb", blank=True)
    word_prev_slide = models.TextField("Home slider – left arrow (read aloud)", default="Previous slide", blank=True)
    word_next_slide = models.TextField("Home slider – right arrow (read aloud)", default="Next slide", blank=True)
    word_viewer_close = models.TextField("Photo viewer – close (read aloud)", default="Close", blank=True)
    word_viewer_prev = models.TextField("Photo viewer – previous (read aloud)", default="Previous", blank=True)
    word_viewer_next = models.TextField("Photo viewer – next (read aloud)", default="Next", blank=True)
    word_join_live = models.TextField("Online Pooja banner – before the countries", default="Join live from", blank=True)
    word_all_locations = models.TextField("Country page – back link", default="All locations", blank=True)
    word_city_one = models.TextField("Country page – one city ({country})", default="city we serve in {country}", blank=True)
    word_city_many = models.TextField("Country page – several cities ({country})", default="cities we serve in {country}", blank=True)
    word_services_online = models.TextField("Country page – services count", default="services you can book online", blank=True)
    word_stat_behind = models.TextField("Country page – time box, behind", default="behind India", blank=True)
    word_stat_ahead = models.TextField("Country page – time box, ahead", default="ahead of India", blank=True)
    word_stat_same = models.TextField("Country page – time box, same", default="same as India", blank=True)
    word_t_same = models.TextField("Time difference – same", default="Same time as India", blank=True)
    word_t_behind = models.TextField("Time difference – behind ({hours})", default="{hours} behind India", blank=True)
    word_t_ahead = models.TextField("Time difference – ahead ({hours})", default="{hours} ahead of India", blank=True)
    word_t_hour = models.TextField("Time difference – the word hour", default="hour", blank=True)
    word_t_hours = models.TextField("Time difference – the word hours", default="hours", blank=True)
    word_t_evening = models.TextField("Ritual time – day before (keep the comma)", default=", the evening before", blank=True)
    word_t_next_day = models.TextField("Ritual time – next day (keep the comma)", default=", the next day", blank=True)
    word_last_updated = models.TextField("Policy pages – before the date", default="Last updated:", blank=True)
    word_min_read = models.TextField("Blog – reading time ({count})", default="{count} min read", blank=True)
    word_slide = models.TextField("Home slider – dots, read aloud ({number})", default="Slide {number}", blank=True)
    word_facebook = models.TextField("Footer icon name – Facebook", default="Facebook", blank=True)
    word_x = models.TextField("Footer icon name – X", default="X", blank=True)
    word_instagram = models.TextField("Footer icon name – Instagram", default="Instagram", blank=True)
    word_linkedin = models.TextField("Footer icon name – LinkedIn", default="LinkedIn", blank=True)
    word_youtube = models.TextField("Footer icon name – YouTube", default="YouTube", blank=True)
    word_home = models.TextField("Path under each banner – first link", max_length=30, default="Home", blank=True)
    word_language = models.TextField("Footer – language label", max_length=30, default="Language", blank=True)
    word_quick_links = models.TextField("Footer – first column heading", default="Quick Links", blank=True)
    word_online_link = models.TextField("Footer – Online Pooja link", default="Online Pooja", blank=True)
    word_more_links = models.TextField("Footer – second column heading", default="More Links", blank=True)
    word_contact = models.TextField("Footer – contact column heading", default="Contact Us", blank=True)
    word_adding = models.TextField("Add to Cart – while adding", default="Adding…", blank=True)
    word_added = models.TextField("Add to Cart – after adding", default="Added", blank=True)
    word_added_note = models.TextField("Add to Cart – message ({service} = service name)",
                                       default="{service} added to cart", blank=True)
    word_added_page = models.TextField("Add to Cart – message after a page reload",
                                       default="{service} added to your cart.", blank=True)
    word_view_cart = models.TextField("Add to Cart – link in the message", default="View cart", blank=True)
    word_social = models.TextField("Footer – social icons tooltip, before the network name", default="Shastrigal on", blank=True)
    deco_corner_left = models.ImageField("Corner pattern – left", upload_to="site/", blank=True, help_text="Home stats strip and About Us – top-left corner. Empty = the original picture.")
    deco_corner_right = models.ImageField("Corner pattern – right", upload_to="site/", blank=True, help_text="Home stats strip and About Us – top-right corner. Empty = the original picture.")
    deco_lamp_left = models.ImageField("Hanging lamp – left", upload_to="site/", blank=True, help_text="Home page numbers strip. Empty = the original picture.")
    deco_lamp_right = models.ImageField("Hanging lamp – right", upload_to="site/", blank=True, help_text="Home page numbers strip. Empty = the original picture.")
    deco_deepam = models.ImageField("Oil lamp (deepam)", upload_to="site/", blank=True, help_text="Bottom of the footer, the Services page help box and the Online Pooja events box. Empty = the original picture.")
    deco_gopuram = models.ImageField("Temple tower (gopuram)", upload_to="site/", blank=True, help_text="The “Have a question?” strip at the bottom of pages. Empty = the original picture.")
    deco_gopuram_side = models.ImageField("Temple tower – side", upload_to="site/", blank=True, help_text="Contact Us – beside the map. Empty = the original picture.")
    pattern_image = models.ImageField(
        "Background pattern", upload_to="site/", blank=True,
        help_text="The faint turning flower pattern behind sections on the Events, Gallery, Mantras, Online Pooja and Services "
                  "pages. A PNG or WebP with a see-through background works best; it is shown pale and slowly turning. "
                  "Empty = the original mandala pattern.")

    phone_primary = models.CharField("Main phone number", max_length=30, blank=True)
    phone_secondary = models.CharField("Second phone number", max_length=30, blank=True)
    whatsapp_number = models.CharField("WhatsApp number", max_length=30, blank=True,
                                       help_text="With country code, digits only, e.g. 918825758721. Shows a floating WhatsApp button.")
    email = models.EmailField("Public email address", blank=True)
    address = models.TextField("Office address", blank=True)
    map_embed_url = models.URLField("Google Map embed link", max_length=1000, blank=True,
                                    help_text="Google Maps → Share → Embed a map → copy only the src=\"…\" link.")
    directions_url = models.URLField("“Get Directions” link", max_length=500, blank=True)

    facebook_url = models.URLField("Facebook page", blank=True)
    instagram_url = models.URLField("Instagram page", blank=True)
    youtube_url = models.URLField("YouTube channel", blank=True)
    twitter_url = models.URLField("X / Twitter page", blank=True)
    linkedin_url = models.URLField("LinkedIn page", max_length=500, blank=True)

    footer_about = models.TextField("Footer short text", blank=True)
    copyright_text = models.CharField("Copyright line", max_length=200, blank=True,
                                      default="© 2026 Homam & Pooja Services. All Rights Reserved.")
    footer_credit = models.CharField("Footer right-side text", max_length=200, blank=True, default="Powered by Devotion & Tradition")
    credit_link_text = models.CharField("Developer credit text", max_length=150, blank=True,
                                        default="Designed & Developed by Vetri IT Systems",
                                        help_text="Shown at the bottom of the footer as a link. Leave empty to hide it.")
    credit_link_url = models.URLField("Developer credit link", max_length=300, blank=True, default="https://vetriitsystems.com/")
    # Language switcher (Google Translate via the free GTranslate widget), shown in the footer
    translate_enabled = models.BooleanField("Show language switcher", default=True)
    translate_languages = models.TextField(
        "Languages in the switcher", blank=True, default=TRANSLATE_LANGUAGES,
        help_text="Language codes separated by commas, e.g. en,ta,hi,te,kn,ml,fr,de. English (en) is the site's own language.")
    footer_descriptor = models.CharField("Footer line under the tagline", max_length=200, blank=True,
                                         help_text="e.g. Online Pooja, Homam & Vedic Priest Services Worldwide")

    google_rating_label = models.CharField("Google rating label", max_length=40, blank=True, default="EXCELLENT")
    google_review_count = models.PositiveIntegerField("Number of Google reviews", default=0)
    google_reviews_url = models.URLField("Google reviews page link", blank=True)

    booking_notification_email = models.EmailField(
        "Send new-booking alerts to", blank=True,
        help_text="Every paid booking and every enquiry is emailed here. Leave empty to use the public email address.")
    additional_charges = models.DecimalField("Additional charges on every order (₹)", max_digits=10, decimal_places=2, default=0)
    # Invoice (PDF emailed to the customer after payment)
    invoice_prefix = models.CharField("Invoice number starts with", max_length=10, default="INV",
                                      help_text="Invoices are numbered INV-2026-0001, INV-2026-0002 … in order.")
    invoice_business_name = models.CharField("Business name on invoice", max_length=150, blank=True,
                                             help_text="Leave empty to use the website name.")
    gstin = models.CharField("GSTIN (optional)", max_length=20, blank=True,
                             help_text="Printed on the invoice only if you fill it in.")
    pan = models.CharField("PAN (optional)", max_length=15, blank=True, help_text="Printed on the invoice only if filled in.")
    invoice_terms = models.TextField("Note at the bottom of the invoice", blank=True,
                                     default="Thank you for your booking. For any questions about this invoice, please contact us.")

    SMTP_SECURITY_CHOICES = [
        ("tls", "TLS / STARTTLS (usually port 587)"),
        ("ssl", "SSL (usually port 465)"),
        ("none", "None (usually port 25)"),
    ]
    smtp_host = models.CharField("SMTP server", max_length=200, blank=True,
                                 help_text="e.g. smtp.gmail.com. Leave empty and emails are only printed in the server terminal.")
    smtp_port = models.PositiveIntegerField("SMTP port", default=587)
    smtp_security = models.CharField("Encryption", max_length=4, choices=SMTP_SECURITY_CHOICES, default="tls")
    smtp_username = models.CharField("SMTP username / login email", max_length=200, blank=True)
    smtp_password = models.CharField("SMTP password", max_length=200, blank=True,
                                     help_text="For Gmail use a 16-letter App Password (Google Account → Security → App passwords).")
    smtp_from_email = models.CharField("“From” address", max_length=200, blank=True,
                                       help_text="e.g. Homam & Pooja Services <no-reply@homampooja.com>. "
                                                 "Leave empty to use the SMTP username.")

    # Currency switcher (top bar) – prices are stored in ₹ and converted in the visitor's browser
    currency_switcher_enabled = models.BooleanField("Show currency switcher (₹ / $ / £ / S$ / A$ / C$ / Dh / RM)", default=True)
    currency_auto_rates = models.BooleanField("Update exchange rates automatically", default=True,
                                              help_text="Fetches today's rates a few times a day. If that fails, the rates below are used.")
    rate_usd = models.DecimalField("₹ for 1 US Dollar ($)", max_digits=8, decimal_places=2, default=Decimal("88.00"))
    rate_gbp = models.DecimalField("₹ for 1 British Pound (£)", max_digits=8, decimal_places=2, default=Decimal("117.00"))
    rate_sgd = models.DecimalField("₹ for 1 Singapore Dollar (S$)", max_digits=8, decimal_places=2, default=Decimal("68.00"))
    rate_aud = models.DecimalField("₹ for 1 Australian Dollar (A$)", max_digits=8, decimal_places=2, default=Decimal("60.00"))
    rate_cad = models.DecimalField("₹ for 1 Canadian Dollar (C$)", max_digits=8, decimal_places=2, default=Decimal("65.00"))
    rate_aed = models.DecimalField("₹ for 1 UAE Dirham (AED)", max_digits=8, decimal_places=2, default=Decimal("25.00"))
    rate_myr = models.DecimalField("₹ for 1 Malaysian Ringgit (RM)", max_digits=8, decimal_places=2, default=Decimal("22.00"))
    show_clock = models.BooleanField("Show IST & local time clock in the top bar", default=True)
    currency_auto_pick = models.BooleanField(
        "Pick the currency from the visitor's location", default=False,
        help_text="Off = every visitor first sees ₹ (what Cashfree really charges) and can choose another currency themselves. "
                  "Foreign prices are always marked “≈” and a note says payment is in ₹.")

    # Overseas customers – shown on country, city, Online Pooja and service pages
    pay_upi = models.BooleanField("UPI (Google Pay, PhonePe, Paytm, BHIM)", default=True)
    pay_indian_cards = models.BooleanField("Indian credit & debit cards", default=True)
    pay_netbanking = models.BooleanField("Net banking & wallets", default=True)
    pay_international_cards = models.BooleanField(
        "International credit & debit cards (Visa, Mastercard, Amex)", default=True,
        help_text="TO CONFIRM: tick only if “International payments” is enabled on your Cashfree account "
                  "(Cashfree Dashboard → Payment Gateway → Payment Methods → International cards).")
    pay_international_cards_label = models.TextField("International cards – name shown", default="International credit & debit cards (Visa, Mastercard, Amex)", blank=True)
    pay_upi_label = models.TextField("UPI – name shown", default="UPI – Google Pay, PhonePe, Paytm, BHIM", blank=True)
    pay_indian_cards_label = models.TextField("Indian cards – name shown", default="Indian credit & debit cards", blank=True)
    pay_netbanking_label = models.TextField("Net banking – name shown", default="Net banking & wallets", blank=True)
    pay_paypal_label = models.TextField("PayPal – name shown", default="PayPal", blank=True)
    pay_paypal = models.BooleanField("PayPal", default=False,
                                     help_text="Tick only if PayPal is enabled on your Cashfree account.")
    payment_note = models.TextField(
        "Payment note", blank=True,
        default="All payments are charged in Indian Rupees (₹) through Cashfree Payments. If you pay with a card from outside India, "
                "your bank converts the amount to your own currency and may add a small conversion fee.")
    prasadam_shipping = models.BooleanField("We courier Prasadam", default=True,
                                            help_text="Untick to hide every Prasadam delivery note on the website.")
    prasadam_countries = models.CharField(
        "Countries we send Prasadam to", max_length=300, blank=True,
        default="India, USA, United Kingdom, Canada, Australia, Singapore, Malaysia, UAE",
        help_text="Comma separated. Client (Dec 2026): India only – no courier for international clients. "
                  "A country or city page shows the Prasadam delivery note only for these countries.")
    prasadam_items = models.CharField(
        "What is sent", max_length=300, blank=True,
        default="Vibhuti, kumkum, akshatha, raksha (sacred thread) and other dry prasadam from your Homam")
    prasadam_days_india = models.CharField("Delivery time – within India", max_length=60, blank=True, default="3 – 7 days",
                                           help_text="TO CONFIRM with the client. Leave empty to hide.")
    prasadam_days_abroad = models.CharField("Delivery time – outside India", max_length=60, blank=True, default="",
                                            help_text="Leave empty while Prasadam is not sent outside India.")
    prasadam_cost = models.TextField(
        "Prasadam courier cost", blank=True,
        default="",
        help_text="TO CONFIRM with the client (within India). Leave empty to hide.")
    prasadam_note = models.TextField(
        "Prasadam note", blank=True,
        default="")
    prasadam_abroad_text = models.TextField(
        "Families outside India", blank=True,
        default="Prasadam is not couriered outside India. The ritual is performed in your family's names, "
                "and you receive its divine blessings.",
        help_text="Shown on country and city pages outside India, and in the online pooja Prasadam box.")

    meta_title = models.CharField("Default SEO title", max_length=200, blank=True,
                                  help_text="Browser tab / Google title for the home page and any page without its own. "
                                            "Leave empty to use the website name.")
    meta_description = models.CharField("Default SEO description", max_length=300, blank=True,
                                        help_text="Short summary shown under the title in Google (about 150–160 characters).")
    meta_keywords = models.CharField("Default SEO keywords", max_length=500, blank=True,
                                     help_text="Comma separated, e.g. homam, pooja, online homam, vedic priests.")

    class Meta:
        verbose_name = "Website Settings (Logo, Contact & Footer)"
        verbose_name_plural = "Website Settings (Logo, Contact & Footer)"

    @property
    def translate_language_list(self):
        langs = [c.strip() for c in (self.translate_languages or "").replace(chr(10), ",").split(",") if c.strip()]
        return (["en"] if "en" not in langs else []) + langs

    def __str__(self):
        return "Website Settings"

    DECORATIONS = {"mandala-corner-left": "deco_corner_left", "mandala-corner-right": "deco_corner_right", "lamp-hang-left": "deco_lamp_left", "lamp-hang-right": "deco_lamp_right", "footer-deepam": "deco_deepam", "gopuram-temple": "deco_gopuram", "gopuram-side-cut": "deco_gopuram_side", "stats-mandala": "pattern_image"}

    def decoration_url(self, name):
        """The uploaded picture for a decoration, or "" to keep the original (static/img/<name>.webp)."""
        field = getattr(self, self.DECORATIONS.get(name, ""), None)
        return field.url if field else ""

    @property
    def fx_note_parts(self):
        """The top-bar currency note split around {currency}: ("Prices in ", " are approximate. …")."""
        before, _, after = (self.word_fx_note or "").partition("{currency}")
        return before, after

    @property
    def payment_methods(self):
        """[(icon, label)] for the payment boxes, in the order customers look for them."""
        rows = [("pay_international_cards", "credit_card", "International credit & debit cards (Visa, Mastercard, Amex)"),
                ("pay_upi", "qr_code_2", "UPI – Google Pay, PhonePe, Paytm, BHIM"),
                ("pay_indian_cards", "credit_card", "Indian credit & debit cards"),
                ("pay_netbanking", "account_balance", "Net banking & wallets"),
                ("pay_paypal", "account_balance_wallet", "PayPal")]
        return [(icon, getattr(self, field + "_label", "") or label) for field, icon, label in rows if getattr(self, field)]

    @property
    def prasadam_country_list(self):
        return [c.strip() for c in (self.prasadam_countries or "").split(",") if c.strip()]

    def ships_prasadam_to(self, country):
        """country: a Country, or its name. True when Prasadam goes there (names compared loosely: UK = United Kingdom)."""
        if not self.prasadam_shipping:
            return False
        names = {country.name, country.code} if hasattr(country, "code") else {country}
        alias = {"uk": "united kingdom", "usa": "united states", "us": "united states", "uae": "united arab emirates"}
        norm = lambda n: alias.get((n or "").strip().lower(), (n or "").strip().lower())
        wanted = {norm(n) for n in names if n}
        return bool(wanted & {norm(n) for n in self.prasadam_country_list})

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def footer_logo_image(self):
        return self.footer_logo or self.logo

    @property
    def alert_email(self):
        return self.booking_notification_email or self.email


# ---------------------------------------------------------------- Pages & sections
class Page(TimeStamped):
    SYSTEM_PAGES = {
        "home": "core:home", "events": "core:events", "services": "services:list",
        "locations": "core:locations", "mantras": "core:mantras", "gallery": "core:gallery",
        "about": "core:about", "contact": "core:contact", "cart": "bookings:cart", "online-pooja": "online_pooja",
        "blog": "blog:list",
        # not a page of its own: holds the boxes shown on every service page (services/page_parts.py)
        "service-page": "services:list",
        # holds the boxes shown on every country and city page (core/overseas.py)
        "country-page": "core:locations",
    }

    title = models.CharField("Page name", max_length=120)
    slug = models.SlugField("Web address name", max_length=120, unique=True,
                            help_text="Used in the link. Built-in pages: home, events, services, locations, online-pooja, mantras, gallery, about, contact, cart, blog. "
                                      "Any other name creates a new page at /page/<name>/.")
    menu_title = models.CharField("Name in top menu", max_length=60, blank=True)
    show_in_menu = models.BooleanField("Show in top menu", default=True)
    show_in_footer = models.BooleanField("Show in footer links", default=True)
    menu_order = models.PositiveIntegerField("Menu position", default=0)

    banner_tag = models.CharField("Banner small label", max_length=120, blank=True, help_text="Small pill above the banner heading, e.g. “VISUAL JOURNEY”.")
    banner_title = models.CharField("Banner heading", max_length=200, blank=True)
    banner_highlight = models.CharField("Banner highlighted words", max_length=120, blank=True,
                                        help_text="Optional words shown in a different colour after the heading.")
    banner_subtitle = models.TextField("Banner sub-text", blank=True)
    banner_button_text = models.CharField("Banner button text", max_length=60, blank=True,
                                          help_text="Optional button under the banner text (About Us page), e.g. “Explore Our Homams”.")
    banner_button_link = models.CharField("Banner button link", max_length=300, blank=True, help_text="e.g. /page/homam/")
    banner_button2_text = models.CharField("Banner second button text", max_length=60, blank=True)
    banner_button2_link = models.CharField("Banner second button link", max_length=300, blank=True,
                                           help_text="e.g. #videos to jump down the page, or whatsapp to open a WhatsApp chat.")
    banner_image = models.ImageField("Banner background image", upload_to="banners/", blank=True)
    banner_image_alt = models.CharField("Banner picture description (alt text)", max_length=250, blank=True,
                                        help_text="Describes the banner picture for Google and screen readers.")

    meta_title = models.CharField("SEO title", max_length=200, blank=True)
    meta_description = models.CharField("SEO description", max_length=300, blank=True)
    meta_keywords = models.CharField("SEO keywords", max_length=500, blank=True,
                                     help_text="Comma separated. Leave empty to use the website's default keywords.")
    is_active = models.BooleanField("Published", default=True)

    class Meta:
        ordering = ["menu_order", "id"]
        verbose_name = "Website Page"
        verbose_name_plural = "Website Pages (Banners & Menu)"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        if self.slug in self.SYSTEM_PAGES:
            return reverse(self.SYSTEM_PAGES[self.slug])
        return reverse("core:custom_page", args=[self.slug])

    @property
    def is_system(self):
        return self.slug in self.SYSTEM_PAGES

    @property
    def active_sections(self):
        return self.sections.filter(is_active=True).prefetch_related("items")


class Section(TimeStamped):
    LAYOUTS = [
        ("intro_split", "Image + Text with icon features (e.g. Our Spiritual Purpose)"),
        ("card_grid", "Cards with image, title, text & button (e.g. Our Services)"),
        ("info_cards", "Cards with image, icon & text, no button (e.g. Our Devotional Approach / Vedic Principles)"),
        ("banner_cta", "Big banner with heading, chips & button (e.g. Online Pooja Worldwide)"),
        ("stats", "Counter numbers strip (e.g. 2,585 Homam)"),
        ("feature_boxes", "Red feature boxes with icons (e.g. Tradition, Devotion & Trust)"),
        ("pricing_split", "Two-panel price banner (e.g. Begin Your Homam Journey)"),
        ("videos", "YouTube / uploaded videos"),
        ("reviews", "Google reviews slider"),
        ("cta_banner", "Red call-to-action with image (e.g. Need Help With Homam?)"),
        ("simple_cta", "Red temple strip with heading & button (e.g. Need Assistance?)"),
        ("who_we_are", "Red heading box + white text box (e.g. Who We Are)"),
        ("checklist_split", "Text with tick-list + image (e.g. Our Commitment / Our Purpose)"),
        ("gallery_grid", "Photo gallery"),
        ("contact_cards", "Address / Phone / Email cards"),
        ("contact_form", "Enquiry form (Schedule a Free Consultation)"),
        ("map", "Google map with address"),
        ("featured_services", "Services from the catalogue (choose category below)"),
        ("rich_text", "Plain heading + paragraph text"),
        ("page_intro", "Big title + text + button with framed photo (e.g. Ceremonies / Kumbabhishekam top)"),
        ("topic_split", "Photo + flower heading + text with boxed points (e.g. Birth & Child Ceremonies)"),
        ("topic_list", "Photo + flower heading + text with flower bullet list (e.g. Spiritual & Ancestral)"),
        ("occasion_banner", "Red box: photo, heading, text & small icon tiles (e.g. Special Occasion Ceremonies)"),
        ("type_cards", "Centred heading + 2-column cards with photo, text & More Info (e.g. Types of Kumbabhishekam)"),
        ("red_split", "Red box with photo + flower heading + text (e.g. Prana Pradishtai)"),
        ("process_steps", "Centred heading + numbered step cards with photos (e.g. Basic Process)"),
        ("enquiry_split", "Red heading box + enquiry form (e.g. Planning a Kumbabhishekam Ceremony?)"),
        ("faq", "Questions & answers (FAQ) – items: title = question, short text = answer"),
        ("ct_items", "Cart – items box words"),
        ("ct_summary", "Cart – summary box words"),
        ("sv_search", "Services – words in the search box at the top"),
        ("sv_filters", "Services – words in the filters"),
        ("sv_results", "Services – words above and under the service cards"),
        ("sv_card", "Service cards – words on every card (all pages)"),
        ("ck_steps", "Checkout – title and steps"),
        ("ck_form", "Checkout – Devotee Details form"),
        ("ck_summary", "Checkout – Order Summary box"),
        ("bl_list", "Blog – words on the article list and cards"),
        ("bl_post", "Blog – words on an article page"),
        ("sp_online", "Service page – How Online Participation Works (online services)"),
        ("sp_inperson", "Service page – How to Book (in-person-only services)"),
        ("sp_journey", "Service page – From Booking to Blessing"),
        ("sp_prepare", "Service page – Prepare for Your Homam"),
        ("sp_sankalpam", "Service page – Details Needed for the Sankalpam"),
        ("sp_gift", "Service page – Book It for a Loved One"),
        ("sp_faq", "Service page – Questions (FAQ)"),
        ("sp_labels", "Service page – labels on every service page (headings, buttons, table words)"),
        ("cp_ribbon", "Country page – strip under the banner (clocks)"),
        ("cp_glance", "Country page – At a Glance"),
        ("cp_time", "Country page – What Time Will It Be for You?"),
        ("cp_online", "Country & city – How Online Participation Works"),
        ("cp_sankalpam", "Country & city – Details Needed for the Sankalpam"),
        ("cp_payment", "Country & city – Payment Methods"),
        ("cp_prasadam", "Country & city – Prasadam"),
        ("cp_popular", "Country page – Popular services"),
        ("cp_cities", "Country page – Cities"),
        ("cp_faq", "Country page – Questions (FAQ)"),
        ("cp_others", "Country page – Other Countries"),
        ("cp_city_note", "City page – box beside the text"),
        ("cp_city_others", "City page – Other Cities"),
        ("loc_finder", "Locations – city finder box with search & buttons"),
        ("loc_network", "Locations – counters + world network map (e.g. One Team, Every Time Zone)"),
        ("loc_regions", "Locations – region tabs + location cards (e.g. Where We Serve)"),
        ("loc_services", "Locations – service cards on red (e.g. Sacred Services in Every City)"),
        ("loc_timezones", "Locations – time zone finder + table + live clocks (e.g. Plan Around Your Time Zone)"),
        ("loc_steps", "Locations – numbered steps with progress line (e.g. How Booking Works)"),
        ("loc_events", "Locations – upcoming event cards from Events (e.g. Plan Ahead for Auspicious Days)"),
        ("loc_contact", "Locations – contact panel with call / WhatsApp / email (e.g. Talk to Our Team)"),
        ("svc_needs", "Services – arch tiles by need that filter the list (e.g. Find the Right Ritual for Your Need)"),
        ("svc_help", "Services – help panel with two buttons (e.g. Not Sure Which Ritual to Choose?)"),
        ("svc_included", "Services – what's included cards + pricing note (e.g. What Is Included With Every Ritual)"),
        ("svc_steps", "Services – zig-zag numbered booking steps (e.g. How Booking Works)"),
        ("svc_spotlight", "Services – spotlight banner with photo, month chips & button (e.g. Monthly Homam)"),
        ("gal_moments", "Gallery – text with diamond counters (e.g. Moments From Our Rituals)"),
        ("gal_albums", "Gallery – stacked-photo album cards (e.g. Featured Ritual Albums)"),
        ("gal_prep", "Gallery – preparation photo cards; only cards with a photo are shown (e.g. Preparing for the Fire)"),
        ("gal_share", "Gallery – share-your-moments strip with WhatsApp button"),
        ("gal_modes", "Gallery – two ticket cards + two buttons (e.g. Be There in Person or Online)"),
        ("gal_social", "Gallery – social links from Site Settings (e.g. Follow Our Journey)"),
        ("op_what", "Online Pooja – three arch cards explaining online pooja (e.g. What Is an Online Pooja?)"),
        ("op_steps", "Online Pooja – numbered steps on a golden path (e.g. How Your Online Pooja Works)"),
        ("op_grid", "Online Pooja – the pooja list with search, category chips and cards (place it where the list should appear)"),
        ("op_receive", "Online Pooja – what you receive + a box for families outside India (e.g. What You Will Receive)"),
        ("op_time", "Online Pooja – live local time for your city + link to the time guide (e.g. Find Your Time)"),
        ("op_prepare", "Online Pooja – preparation checklist cards (e.g. Prepare for Your Online Pooja)"),
        ("op_compare", "Online Pooja – online vs in person comparison (e.g. Online or In Person?)"),
        ("op_events", "Online Pooja – events banner with button (e.g. Join Our Online Pooja Events)"),
        ("ev_featured", "Events – the first event as a large featured card (e.g. Featured Online Pooja Event)"),
        ("ev_open", "Events – the other events as cards, or a ‘next event soon’ note when none is open (e.g. Events Open for Booking)"),
        ("ev_notify", "Events – ‘tell me about new events’ form (e.g. Never Miss a Sacred Event)"),
        ("ev_steps", "Events – booking steps on a winding lamp-lit path (e.g. How to Book an Online Pooja Event)"),
        ("ev_receive", "Events – four assurances around a glowing seal (e.g. How You Will Know Your Pooja Is Offered)"),
        ("ev_time", "Events – live world clocks for each city (e.g. Join Online Pooja Events from Anywhere)"),
        ("mn_library", "Mantras – the mantra cards with badges (e.g. Our Mantra Library)"),
        ("mn_days", "Mantras – day-of-the-week table (e.g. Chant by Day of the Week)"),
        ("mn_ritual", "Mantras – each mantra with its related homam / pooja (e.g. From Chanting to Ritual)"),
        ("mn_basics", "Mantras – palm-leaf manuscript cards (e.g. Understanding Mantras and Ashtothram)"),
        ("mn_steps", "Mantras – steps strung on a japa mala (e.g. How to Chant at Home)"),
        ("mn_learn", "Mantras – temple-pillar cards (e.g. Learn With Shastrigal)"),
    ]
    IMAGE_POSITIONS = [("left", "Image on the left"), ("right", "Image on the right")]

    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name="sections", verbose_name="Shown on page")
    layout = models.CharField("Section design", max_length=40, choices=LAYOUTS)
    admin_label = models.CharField("Internal name (only you see this)", max_length=120, blank=True,
                                   help_text="e.g. “Home – Our Services”. Helps you find the section later.")

    tag_line = models.CharField("Small label above heading", max_length=120, blank=True, help_text="e.g. “OUR SPIRITUAL PURPOSE”")
    heading = models.CharField("Main heading", max_length=200, blank=True)
    highlight = models.CharField("Highlighted heading words", max_length=200, blank=True,
                                 help_text="Shown on a new line / in accent colour, e.g. “Closer to Every Home”.")
    sub_heading = models.CharField("Sub heading", max_length=300, blank=True)
    description = models.TextField("Paragraph text", blank=True, help_text="Press Enter twice for a new paragraph.")
    extra_text = models.CharField("Extra text (price / note)", max_length=120, blank=True,
                                  help_text="Used by some designs, e.g. “₹11,000” in the price banner.")

    image = models.ImageField("Main image", upload_to="sections/", blank=True)
    image_2 = models.ImageField("Second image", upload_to="sections/", blank=True,
                                help_text="Used by the two-panel price banner and some decorations.")
    background_image = models.ImageField("Background image", upload_to="sections/", blank=True)
    image_position = models.CharField("Image position", max_length=10, choices=IMAGE_POSITIONS, default="left")
    image_alt = models.CharField("Picture description (alt text)", max_length=250, blank=True, help_text="Describes the picture for Google and screen readers. Leave empty to use the heading.")

    button_text = models.CharField("Button text", max_length=60, blank=True)
    button_link = models.CharField("Button link", max_length=300, blank=True, help_text="e.g. /services/ or /contact/ or a full https:// link. Type whatsapp to open a WhatsApp chat.")
    button2_text = models.CharField("Second button text", max_length=60, blank=True)
    button2_link = models.CharField("Second button link", max_length=300, blank=True, help_text="Same as above – whatsapp opens a WhatsApp chat.")

    service_category = models.ForeignKey("services.ServiceCategory", on_delete=models.SET_NULL, null=True, blank=True,
                                         verbose_name="Services category to show",
                                         help_text="Only for “Services from the catalogue”. Empty = featured services.")
    item_limit = models.PositiveIntegerField("Maximum items to show", default=0, help_text="0 = show all")

    order = models.PositiveIntegerField("Position on page", default=0, help_text="Smaller numbers appear first.")
    is_active = models.BooleanField("Visible", default=True)
    words = models.JSONField("Small words in this section", default=dict, blank=True,
                             help_text="Labels, buttons and notes of this section – see core/section_words.py.")

    class Meta:
        ordering = ["page", "order", "id"]
        verbose_name = "Page Section"
        verbose_name_plural = "Page Sections (Headings, Text & Images)"

    def __str__(self):
        return self.admin_label or f"{self.page} – {self.heading or self.get_layout_display()}"

    @property
    def design_name(self):
        return self.get_layout_display().split(" (")[0]

    @property
    def template(self):
        return f"sections/{self.layout}.html"

    @property
    def paragraphs(self):
        return [p.strip() for p in self.description.split("\n\n") if p.strip()]

    @property
    def w(self):
        """This section's small words: what the admin saved, else today's words (core/section_words.py)."""
        from .section_words import defaults
        words = defaults(self.layout)
        words.update({k: v for k, v in (self.words or {}).items() if v})
        return words

    @property
    def count_line(self):
        """Extra text split around {count}, e.g. ("Based on ", " reviews")."""
        before, _, after = (self.extra_text or "").partition("{count}")
        return before, after

    @property
    def active_items(self):
        return [i for i in self.items.all() if i.is_active]


class SectionItem(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="items")
    title = models.CharField("Title", max_length=150, blank=True)
    description = models.TextField("Short text", blank=True)
    icon = models.CharField("Icon", max_length=60, choices=ICON_CHOICES, blank=True)
    image = models.ImageField("Image", upload_to="sections/items/", blank=True)
    image_alt = models.CharField("Picture description (alt text)", max_length=250, blank=True, help_text="Describes the picture for Google and screen readers. Leave empty to use the title.")
    value = models.CharField("Number / value", max_length=40, blank=True, help_text="For counters, e.g. 2585")
    button_text = models.CharField("Button text", max_length=60, blank=True)
    link = models.CharField("Link", max_length=300, blank=True)
    order = models.PositiveIntegerField("Position", default=0)
    is_active = models.BooleanField("Visible", default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Item (card / feature / counter)"
        verbose_name_plural = "Items inside this section (cards, features, counters, chips)"

    def __str__(self):
        return self.title or f"Item {self.pk}"


# ---------------------------------------------------------------- Home slider
class HeroSlide(models.Model):
    small_title = models.CharField("Small line above title", max_length=150, blank=True, default="|| Om Sri Ganeshaya Namaha ||")
    title = models.CharField("Slide title", max_length=150)
    description = models.TextField("Slide text", blank=True)
    image = models.ImageField("Slide image", upload_to="slides/", help_text="Wide image, at least 1600×900.")
    image_alt = models.CharField("Picture description (alt text)", max_length=250, blank=True, help_text="Describes the picture for Google and screen readers. Leave empty to use the slide title.")
    button_text = models.CharField("Button text", max_length=60, blank=True, default="Book Homam")
    button_link = models.CharField("Button link", max_length=300, blank=True, default="/services/")
    LAYOUTS = [("left", "Photo – text on the left"),
               ("panel", "Red panel – text centred on a red panel at the left (for banner images with a design on the left)"),
               ("art", "Designed banner – text only on the image's own empty left side (no extra decoration)")]
    layout = models.CharField("Slide design", max_length=10, choices=LAYOUTS, default="left")
    order = models.PositiveIntegerField("Position", default=0)
    is_active = models.BooleanField("Visible", default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Home Banner Slide"
        verbose_name_plural = "Home Banner Slides"

    def __str__(self):
        return self.title


# ---------------------------------------------------------------- Content collections
class Testimonial(models.Model):
    name = models.CharField("Reviewer name", max_length=100)
    photo = models.ImageField("Photo (optional)", upload_to="reviews/", blank=True)
    rating = models.PositiveSmallIntegerField("Stars (1–5)", default=5)
    review = models.TextField("Review text")
    time_label = models.CharField("When", max_length=50, blank=True, default="2 years ago")
    order = models.PositiveIntegerField("Position", default=0)
    is_active = models.BooleanField("Visible", default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Google Review"
        verbose_name_plural = "Google Reviews / Testimonials"

    def __str__(self):
        return self.name

    @property
    def initials(self):
        parts = self.name.split()
        return "".join(p[0] for p in parts[:2]).upper()

    @property
    def stars(self):
        return range(min(self.rating, 5))


class Video(models.Model):
    title = models.CharField("Video title", max_length=200)
    label = models.CharField("Small label on video", max_length=80, blank=True, help_text="e.g. “Vedic Agni Homam Ceremony”")
    youtube_url = models.URLField("YouTube link", blank=True, help_text="Paste a normal YouTube link. Leave empty if uploading a file.")
    video_file = models.FileField("Or upload a video file (MP4)", upload_to="videos/", blank=True)
    thumbnail = models.ImageField("Cover image", upload_to="videos/thumbs/", blank=True)
    thumbnail_alt = models.CharField("Cover picture description (alt text)", max_length=250, blank=True,
                                     help_text="Describes the video for Google and screen readers. Leave empty to use the title.")
    show_on_home = models.BooleanField("Show on Home page", default=True)
    show_on_gallery = models.BooleanField("Show on Gallery page", default=True)
    order = models.PositiveIntegerField("Position", default=0)
    is_active = models.BooleanField("Visible", default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Video"
        verbose_name_plural = "Videos (YouTube & Uploads)"

    def __str__(self):
        return self.title

    @property
    def youtube_id(self):
        url = self.youtube_url or ""
        for marker in ("v=", "youtu.be/", "embed/", "shorts/"):
            if marker in url:
                return url.split(marker, 1)[1].split("&")[0].split("?")[0].split("/")[0]
        return ""

    @property
    def embed_url(self):
        return f"https://www.youtube.com/embed/{self.youtube_id}" if self.youtube_id else ""


class VideoSection(Section):
    """Same rows as Website Sections, limited to the video blocks – gives the admin one simple
    “Show on website” switch for the Home and Gallery video sections."""
    class Meta:
        proxy = True
        verbose_name = "Video section"
        verbose_name_plural = "Videos – Show / hide sections"


class GalleryImage(models.Model):
    CATEGORIES = [("homam", "Homam"), ("pooja", "Poojas"), ("ceremony", "Ceremonies"),
                  ("kumbabhishekam", "Kumbabhishekam"), ("preparation", "Preparation")]
    title = models.CharField("Caption", max_length=150, blank=True, help_text="One line that says what the photo shows.")
    image = models.ImageField("Photo", upload_to="gallery/",
                              help_text="Upload the photo as it is (any size): it is made smaller for the website automatically. "
                                        "Tile sizes on the Gallery page are set automatically too.")
    category = models.CharField("Ritual type", max_length=20, choices=CATEGORIES, default="homam",
                                help_text="Used for the filter buttons above the gallery.")
    alt_text = models.CharField("Picture description (alt text)", max_length=250, blank=True,
                                help_text="A different description for every photo. Leave empty to use the caption.")
    book_link = models.CharField("“Book this ritual” link (optional)", max_length=300, blank=True,
                                 help_text="e.g. /services/maha-ganapathi-homam/ when the photo belongs to a service.")
    is_large = models.BooleanField("Show as a big tile", default=False)
    order = models.PositiveIntegerField("Position", default=0)
    is_active = models.BooleanField("Visible", default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Gallery Photo"
        verbose_name_plural = "Gallery Photos"

    def __str__(self):
        return self.title or f"Photo {self.pk}"

    MAX_SIDE = 1400  # longest side, in pixels, of a gallery photo on the website

    def save(self, *args, **kwargs):
        """A newly uploaded photo is turned into a WebP at most 1400 px wide/tall, so a 10 MB phone photo
        becomes about 100–300 KB. Photos already on the site are left as they are."""
        f = self.image
        if f and not getattr(f, "_committed", True):
            import io, os
            from django.core.files.base import ContentFile
            from PIL import Image, ImageOps
            try:
                im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
                im.thumbnail((self.MAX_SIDE, self.MAX_SIDE), Image.LANCZOS)
                buf = io.BytesIO()
                im.save(buf, "WEBP", quality=72, method=6)
                name = slugify(os.path.splitext(os.path.basename(f.name))[0])[:80] or "photo"
                self.image = ContentFile(buf.getvalue(), name=f"{name}.webp")
            except Exception:
                pass  # not a picture Pillow can read: keep the upload as it is
        super().save(*args, **kwargs)


class Mantra(TimeStamped):
    name = models.CharField("Mantra name", max_length=150)
    slug = models.SlugField("Web address name", max_length=160, unique=True, blank=True)
    deity = models.CharField("Deity", max_length=100, blank=True)
    image = models.ImageField("Image", upload_to="mantras/")
    short_description = models.TextField("Short description (on card)")
    card_text = models.CharField("Line on the Mantra Library card", max_length=250, blank=True,
                                 help_text="One short sentence for the card on the Mantras page. Empty = the short description is used.")
    content = models.TextField("Mantra verses – English", blank=True,
                               help_text="One verse per line. Shown in the English tab.")
    content_tamil = models.TextField("Mantra verses – Tamil", blank=True,
                                     help_text="Filled in automatically from the English verses when you save. You can correct it here.")
    content_hindi = models.TextField("Mantra verses – Hindi", blank=True,
                                     help_text="Filled in automatically from the English verses when you save. You can correct it here.")
    auto_translate = models.BooleanField("Create Tamil & Hindi automatically", default=True,
                                         help_text="When the English verses change, the Tamil and Hindi verses are re-created on save. "
                                                   "Untick this if you have corrected them by hand.")
    about_heading = models.CharField("About box heading", max_length=150, blank=True,
                                     help_text="e.g. About Goddess Varahi. Leave empty to use “About <Deity>”.")
    meaning = models.TextField("About text / meaning & benefits", blank=True)
    audio_file = models.FileField("Audio (optional MP3)", upload_to="mantras/audio/", blank=True)
    order = models.PositiveIntegerField("Position", default=0)
    is_active = models.BooleanField("Visible", default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Mantra"
        verbose_name_plural = "Mantras"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:160]
        if self.auto_translate and self.content.strip():
            old = Mantra.objects.filter(pk=self.pk).values_list("content", flat=True).first() if self.pk else None
            changed = old is None or old != self.content
            from .translit import transliterate
            if changed or not self.content_tamil.strip():
                self.content_tamil = transliterate(self.content, "tamil")
            if changed or not self.content_hindi.strip():
                self.content_hindi = transliterate(self.content, "hindi")
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("core:mantra_detail", args=[self.slug])

    @property
    def about_title(self):
        return self.about_heading or (f"About {self.deity}" if self.deity else f"About {self.name}")

    @property
    def verse_tabs(self):
        """(key, label, icon, lines) for the language tabs on the mantra page."""
        tabs = [("english", "English", "menu_book", self.content),
                ("tamil", "Tamil", "translate", self.content_tamil),
                ("hindi", "Hindi", "self_improvement", self.content_hindi)]
        return [(k, label, icon, [ln for ln in text.splitlines() if ln.strip()]) for k, label, icon, text in tabs if text.strip()]


class Event(TimeStamped):
    title = models.CharField("Event title", max_length=200)
    slug = models.SlugField("Web address name", max_length=210, unique=True, blank=True)
    event_type = models.CharField("Event type label", max_length=80, blank=True, default="Online Pooja Event")
    image = models.ImageField("Event image", upload_to="events/")
    image_alt = models.CharField("Picture description (alt text)", max_length=200, blank=True,
                                 help_text="What the picture shows, for Google and screen readers. Empty = the event title.")
    description = models.TextField("Description")
    card_text = models.CharField("Short text on the event card", max_length=300, blank=True,
                                 help_text="One or two sentences, shown when this event is the big top card on the Events page (the event with the lowest Position). Empty = the start of the description is used.")
    start_date = models.DateField("Starts on", null=True, blank=True)
    end_date = models.DateField("Ends on", null=True, blank=True)
    venue = models.CharField("Venue / mode", max_length=200, blank=True)
    service = models.ForeignKey("services.Service", on_delete=models.SET_NULL, null=True, blank=True,
                                verbose_name="Book this service when “Book Now” is clicked",
                                help_text="Customers go to this service to pay. Empty = Contact page.")
    button_text = models.CharField("Button text", max_length=40, default="Book Now")
    order = models.PositiveIntegerField("Position", default=0, help_text="Lowest number = the big top card on the Events page; the others show in the “Open for Booking” row.")
    is_active = models.BooleanField("Visible", default=True)

    class Meta:
        ordering = ["order", "-start_date", "id"]
        verbose_name = "Event"
        verbose_name_plural = "Upcoming Events"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:200]
        super().save(*args, **kwargs)

    @property
    def book_url(self):
        return self.service.get_absolute_url() if self.service else reverse("core:contact")


# ---------------------------------------------------------------- Locations
class Country(models.Model):
    name = models.CharField("Country", max_length=100)
    code = models.CharField("Short code", max_length=5, blank=True, help_text="e.g. USA, IN, UK")
    intro = models.TextField("Region intro (Locations page)", blank=True,
                             help_text="One or two sentences shown above this region's cities on the Locations page.")
    map_longitude = models.FloatField("Map pin – longitude", null=True, blank=True,
                                      help_text="Where this region's gold pin sits on the Locations map, e.g. -96 for the USA, "
                                                "80.3 for Chennai. The map shows longitude -135 to 165. Empty = no pin.")
    map_latitude = models.FloatField("Map pin – latitude", null=True, blank=True,
                                     help_text="e.g. 39 for the USA, 13.1 for Chennai (the map shows latitude 70 to -45).")
    order = models.PositiveIntegerField("Position", default=0)
    is_active = models.BooleanField("Visible", default=True)
    services = models.ManyToManyField("services.Service", blank=True, related_name="countries",
                                      verbose_name="Services available in this country",
                                      help_text="Leave empty to show ALL services in every city of this country. "
                                                "Tick services only to limit this country to them. "
                                                "A city with its own ticked services uses the city's list instead.")

    # Country page (/locations/<web address name>/)
    slug = models.SlugField("Web address name", max_length=60, blank=True, null=True, unique=True,
                            help_text="The country page's address, e.g. usa → /locations/usa/. Empty = no country page.")
    page_heading = models.CharField("Country page heading", max_length=200, blank=True,
                                    help_text="Empty = “Online Homam & Pooja for Families in <country>”")
    banner_subtitle = models.CharField("Country page – line under the heading", max_length=300, blank=True)
    banner_image = models.ImageField("Country page – banner picture", upload_to="locations/", blank=True,
                                     help_text="Wide picture, about 1920 × 640. It sits on the left behind the heading; "
                                               "the turning globe pointing at this country is drawn on the right.")
    banner_image_alt = models.CharField("Banner picture description (for Google)", max_length=200, blank=True)
    content = models.TextField("Country page text", blank=True,
                               help_text="A blank line starts a new paragraph. Shown under the banner, after the region intro.")
    meta_title = models.CharField("SEO title", max_length=200, blank=True)
    meta_description = models.CharField("SEO description", max_length=300, blank=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Country"
        verbose_name_plural = "Locations – Countries"

    def __str__(self):
        return self.name

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.slug and City.objects.filter(slug=self.slug).exists():
            raise ValidationError({"slug": "A city page already uses this web address name."})

    def get_absolute_url(self):
        return reverse("core:location_detail", args=[self.slug]) if self.slug else reverse("core:locations")

    @property
    def display_heading(self):
        the = "the " if self.name in ("USA", "UAE", "United Kingdom", "Netherlands") else ""
        return self.page_heading or f"Online Homam & Pooja for Families in {the}{self.name}"


class City(TimeStamped):
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="cities", verbose_name="Country")
    name = models.CharField("City / State", max_length=100)
    code = models.CharField("Short code (badge)", max_length=5, blank=True, help_text="e.g. AZ, CA, NY")
    slug = models.SlugField("Web address name", max_length=120, unique=True, blank=True)
    banner_image = models.ImageField("Banner image", upload_to="locations/", blank=True)
    heading = models.CharField("Page heading", max_length=200, blank=True,
                               help_text="Empty = “Homam & Pooja Services in <city>”")
    intro = models.TextField("Introduction text", blank=True)
    content = models.TextField("More details", blank=True)
    services = models.ManyToManyField("services.Service", blank=True, related_name="cities",
                                      verbose_name="Services available here",
                                      help_text="Leave empty to use the country's services (or ALL services if the country has none ticked). Tick services only to limit this city to them.")
    in_person_available = models.BooleanField(
        "In-person (offline) services here", default=False,
        help_text="Tick only where our priests really perform in person. Unticked = this page lists online services only "
                  "and says that the rituals are performed by our priests in India and streamed live.")
    time_zone = models.CharField(
        "Time zone", max_length=60, blank=True,
        help_text="For the live local clock and the ritual-time finder on the Locations page, written as a time zone name "
                  "such as America/New_York, Europe/London, Asia/Dubai, Australia/Sydney. Empty = no clock.")
    order = models.PositiveIntegerField("Position", default=0)
    is_active = models.BooleanField("Visible", default=True)

    class Meta:
        ordering = ["country__order", "order", "name"]
        verbose_name = "City / State"
        verbose_name_plural = "Locations – Cities & States"

    def __str__(self):
        return f"{self.name}, {self.country}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.name}-{self.country.name}")[:120]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("core:location_detail", args=[self.slug])

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.slug and Country.objects.filter(slug=self.slug).exists():
            raise ValidationError({"slug": "A country page already uses this web address name."})

    @property
    def display_heading(self):
        return self.heading or f"Homam & Pooja Services in {self.name}"

    def available_services(self):
        """City's own ticked services, else the country's ticked services, else every active service."""
        from services.models import Service
        qs = None
        for chosen in (self.services, self.country.services):
            if chosen.filter(is_active=True).exists():
                qs = chosen.filter(is_active=True)
                break
        if qs is None:
            qs = Service.objects.filter(is_active=True)
        if not self.in_person_available:   # no in-person services claimed where we do not operate
            qs = qs.filter(online_enabled=True)
        return qs


# ---------------------------------------------------------------- Enquiries
class ContactEnquiry(models.Model):
    STATUS = [("new", "New"), ("contacted", "Contacted"), ("closed", "Closed")]
    name = models.CharField("Name", max_length=120)
    phone = models.CharField("WhatsApp / phone (with country code)", max_length=30)
    email = models.EmailField("Email")
    country = models.CharField("Country", max_length=60, blank=True)
    pooja_name = models.CharField("Pooja / Homam wanted", max_length=150, blank=True)
    preferred_date = models.DateField("Preferred date", null=True, blank=True)
    message = models.TextField("Message", blank=True)
    status = models.CharField("Status", max_length=20, choices=STATUS, default="new")
    admin_notes = models.TextField("Your notes", blank=True)
    created_at = models.DateTimeField("Received on", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Contact Enquiry"
        verbose_name_plural = "Contact Enquiries (from website form)"

    def __str__(self):
        return f"{self.name} – {self.pooja_name or 'Enquiry'}"


class PolicyPage(TimeStamped):
    """Terms & Conditions, Privacy Policy, Refund Policy … – each has its own page (/privacy-policy/), linked in the footer."""

    title = models.CharField("Page heading", max_length=150)
    slug = models.SlugField("Web address name", max_length=120, unique=True,
                            help_text="The page's address, e.g. privacy-policy → /privacy-policy/.")
    intro = models.TextField("Short line under the heading", blank=True)
    content = models.TextField(
        "Page text",
        help_text="Write normally. A line starting with ## becomes a heading, a line starting with - becomes a bullet point, "
                  "and **words** become bold. Leave an empty line between paragraphs.")
    last_updated = models.DateField("Last updated", blank=True, null=True)
    show_in_footer = models.BooleanField("Show in footer", default=True)
    footer_order = models.PositiveIntegerField("Position in footer", default=0)
    is_active = models.BooleanField("Published", default=True)

    class Meta:
        ordering = ["footer_order", "id"]
        verbose_name = "Policy Page"
        verbose_name_plural = "Policy Pages (Terms, Privacy …)"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:policy_page", args=[self.slug])



class OldAddress(models.Model):
    """An address from the old website (shastrigal.net) that now opens a page of this website (301 redirect)."""
    old_path = models.CharField("Old address", max_length=300, unique=True,
                                help_text="Only the part after the domain, e.g. /product/navagraha-homam/")
    new_url = models.CharField("Opens this page", max_length=300,
                               help_text="Address on this website, e.g. /services/navagraha-homam/")
    is_active = models.BooleanField("Active", default=True)

    class Meta:
        ordering = ["old_path"]
        verbose_name = "Old website address (redirect)"
        verbose_name_plural = "Old website addresses (redirects)"

    def __str__(self):
        return f"{self.old_path} → {self.new_url}"

    @staticmethod
    def clean_path(path):
        path = "/" + (path or "").split("?")[0].split("#")[0].strip().strip("/").lower()
        return path if path == "/" else path + "/"

    def save(self, *args, **kwargs):
        if "://" in self.old_path:
            from urllib.parse import urlparse
            self.old_path = urlparse(self.old_path).path
        self.old_path = self.clean_path(self.old_path)
        super().save(*args, **kwargs)
