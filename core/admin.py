import types

from django import forms
from django.contrib import admin, messages
from django.shortcuts import redirect
from django.urls import path, reverse
from django.utils.html import format_html

from .models import (PolicyPage, City, ContactEnquiry, Country, Event, GalleryImage, HeroSlide, Mantra, Page, Section,
                     SectionItem, SiteSettings, Testimonial, Video, VideoSection, Wording)


def thumb(image, size=60):
    if image:
        return format_html('<img src="{}" style="height:{}px;width:auto;border-radius:6px;object-fit:cover">', image.url, size)
    return "—"


# --------------------------------------------------------------- Menu order on the admin home page
MODEL_ORDER = [
    # 1. Website content
    "SiteSettings", "Page", "Section", "HeroSlide", "Testimonial", "VideoSection", "Video", "GalleryImage", "Event", "Mantra",
    "Country", "City", "ContactEnquiry", "PolicyPage", "Wording",
    # 2. Services
    "ServiceCategory", "Service",
    # 3. Bookings
    "Booking",
]
_original_get_app_list = admin.AdminSite.get_app_list


def _ordered_app_list(self, request, app_label=None):
    apps = _original_get_app_list(self, request, app_label)
    for app in apps:
        app["models"].sort(key=lambda m: MODEL_ORDER.index(m["object_name"]) if m["object_name"] in MODEL_ORDER else 99)
    return apps


admin.site.get_app_list = types.MethodType(_ordered_app_list, admin.site)


# --------------------------------------------------------------- Website settings (single record)
class SiteSettingsForm(forms.ModelForm):
    # The saved password is never shown again; leaving the box empty keeps it.
    smtp_password = forms.CharField(
        label="SMTP password", required=False, strip=False,
        widget=forms.PasswordInput(render_value=False, attrs={"autocomplete": "new-password"}),
        help_text="For Gmail use a 16-letter App Password (Google Account → Security → App passwords). "
                  "Leave empty to keep the saved password.")
    clear_smtp_password = forms.BooleanField(label="Remove saved SMTP password", required=False)

    class Meta:
        model = SiteSettings
        fields = "__all__"

    def clean(self):
        data = super().clean()
        if data.get("clear_smtp_password"):
            data["smtp_password"] = ""
        elif not data.get("smtp_password") and self.instance.pk:
            data["smtp_password"] = self.instance.smtp_password
        return data


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    form = SiteSettingsForm
    fieldsets = (
        ("Logo & Name", {"fields": ("site_name", "tagline", "logo", "logo_preview", "logo_alt", "footer_logo", "footer_logo_preview", "footer_logo_alt")}),
        ("Contact Details", {"fields": ("phone_primary", "phone_secondary", "whatsapp_number", "email", "address",
                                        "map_embed_url", "directions_url")}),
        ("Social Media Links", {"fields": ("facebook_url", "instagram_url", "twitter_url", "linkedin_url", "youtube_url")}),
        ("Footer", {"fields": ("footer_about", "footer_descriptor", "copyright_text", "footer_credit",
                               "credit_link_text", "credit_link_url")}),
        ("Language Switcher", {"fields": ("translate_enabled", "translate_languages"),
                               "description": "Shown in the footer. Pages are translated live by Google, so new services, cards "
                                              "and text added in English are translated too."}),
        ("Top Bar: Clock & Currency", {"fields": ("show_clock", "currency_switcher_enabled", "currency_auto_pick", "currency_auto_rates",
                                                  ("rate_usd", "rate_gbp", "rate_sgd")),
                                       "description": "Prices are entered in ₹. Visitors can switch to $, £ or S$ in the top bar; "
                                                      "payment is always taken in ₹ (INR)."}),
        ("Overseas Customers: Payment Methods", {
            "fields": ("pay_international_cards", "pay_upi", "pay_indian_cards", "pay_netbanking", "pay_paypal", "payment_note"),
            "description": "Shown on country pages, city pages, the Online Pooja page and service pages. "
                           "Tick only what your Cashfree account really accepts."}),
        ("Overseas Customers: Prasadam Delivery", {
            "fields": ("prasadam_shipping", "prasadam_countries", "prasadam_items", ("prasadam_days_india", "prasadam_days_abroad"),
                       "prasadam_cost", "prasadam_note", "prasadam_abroad_text"),
            "description": "Fields marked TO CONFIRM hold rough values for now. Please check them before the website goes live."}),
        ("Google Reviews Badge", {"fields": ("google_rating_label", "google_review_count", "google_reviews_url")}),
        ("Booking & Payment", {"fields": ("booking_notification_email", "additional_charges",
                                          "invoice_prefix", "invoice_business_name", ("gstin", "pan"), "invoice_terms"),
                               "description": "Cashfree keys are kept safely in the .env file on the server."}),
        ("Email (SMTP) Settings", {
            "fields": ("smtp_host", ("smtp_port", "smtp_security"), "smtp_username", "smtp_password",
                       "clear_smtp_password", "smtp_from_email", "smtp_status", "test_email_button"),
            "description": "Booking confirmations and enquiry alerts are sent through this mail account. "
                           "Save first, then use “Send test email” to check it works."}),
        ("SEO (Google search) & Favicon", {
            "fields": ("meta_title", "meta_description", "meta_keywords", "favicon", "favicon_preview"),
            "description": "Defaults for the whole website. Each page and service can override these in its own SEO section."}),
    )
    readonly_fields = ("logo_preview", "footer_logo_preview", "favicon_preview", "smtp_status", "test_email_button")

    @admin.display(description="Favicon preview")
    def favicon_preview(self, obj):
        return thumb(obj.favicon, 32)

    @admin.display(description="Status")
    def smtp_status(self, obj):
        if obj.smtp_host and obj.smtp_username:
            pw = "password saved" if obj.smtp_password else "no password saved"
            return format_html('<b style="color:#1a7f37">Active</b> – sending through {} as {} ({})',
                               obj.smtp_host, obj.smtp_username, pw)
        return format_html('<b style="color:#b35900">Not set up</b> – emails are only printed in the server terminal.')

    @admin.display(description="Test")
    def test_email_button(self, obj):
        return format_html('<a class="button" href="{}">Send test email</a> '
                           '<span style="color:#666">to {}</span>',
                           reverse("admin:core_sitesettings_test_email"),
                           obj.alert_email or "your admin account email")

    def get_urls(self):
        return [path("test-email/", self.admin_site.admin_view(self.test_email_view),
                     name="core_sitesettings_test_email")] + super().get_urls()

    def test_email_view(self, request):
        from bookings.emails import send_test_email

        site = SiteSettings.load()
        to = site.alert_email or request.user.email
        back = redirect(reverse("admin:core_sitesettings_change", args=[site.pk]))
        if not self.has_change_permission(request, site):
            return back
        if not to:
            messages.error(request, "Add a “Send new-booking alerts to” address (or an email on your admin user) first.")
            return back
        from django.conf import settings as dj_settings
        via = "Brevo API" if getattr(dj_settings, "BREVO_API_KEY", "") else f"SMTP ({site.smtp_host or 'not set'})"
        try:
            send_test_email(to, site)
        except Exception as exc:
            messages.error(request, f"Test email failed (sent via {via}): {exc}")
        else:
            if via == "Brevo API":
                messages.success(request, f"Test email sent to {to} through Brevo. Check the inbox (and spam folder).")
            elif site.smtp_host and site.smtp_username:
                messages.success(request, f"Test email sent to {to}. Check the inbox (and spam folder).")
            else:
                messages.warning(request, "SMTP is not set up, so the test email was only printed in the server terminal.")
        return back

    @admin.display(description="Header logo preview")
    def logo_preview(self, obj):
        return thumb(obj.logo, 70)

    @admin.display(description="Footer logo preview")
    def footer_logo_preview(self, obj):
        return thumb(obj.footer_logo_image, 70)

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = SiteSettings.load()
        return redirect(reverse("admin:core_sitesettings_change", args=[obj.pk]))


# --------------------------------------------------------------- Pages & sections
# Which boxes each section design actually uses (the rest are hidden on the section form).
SECTION_FIELDS = {
    "intro_split": ["tag_line", "heading", "highlight", "description", "image", "image_position", "button_text", "button_link"],
    "card_grid": ["tag_line", "heading", "sub_heading"],
    "info_cards": ["tag_line", "heading", "sub_heading"],
    "banner_cta": ["heading", "highlight", "description", "background_image", "button_text", "button_link"],
    "stats": ["heading", "background_image"],
    "feature_boxes": ["tag_line", "heading", "sub_heading"],
    "pricing_split": ["tag_line", "heading", "highlight", "description", "extra_text", "image", "image_2",
                      "button_text", "button_link"],
    "videos": ["tag_line", "heading", "sub_heading", "button_text", "button_link"],
    "reviews": ["heading", "sub_heading"],
    "cta_banner": ["heading", "description", "image", "background_image", "button_text", "button_link"],
    "simple_cta": ["heading", "description", "button_text", "button_link", "button2_text", "button2_link"],
    "who_we_are": ["heading", "description"],
    "checklist_split": ["heading", "description", "image", "image_position", "button_text", "button_link"],
    "gallery_grid": ["tag_line", "heading", "sub_heading", "button_text"],
    "contact_cards": [],
    "contact_form": ["heading", "highlight", "description", "image", "button_text"],
    "map": ["heading", "button_text"],
    "featured_services": ["tag_line", "heading", "sub_heading", "button_text", "button_link", "service_category", "item_limit"],
    "rich_text": ["tag_line", "heading", "sub_heading", "description", "image", "button_text", "button_link"],
    "page_intro": ["heading", "highlight", "description", "image", "image_position", "button_text", "button_link"],
    "topic_split": ["heading", "description", "image", "image_position"],
    "topic_list": ["heading", "description", "image", "image_position"],
    "occasion_banner": ["heading", "description", "image"],
    "type_cards": ["heading", "description"],
    "red_split": ["heading", "description", "image", "image_position"],
    "process_steps": ["heading", "description"],
    "enquiry_split": ["heading", "highlight", "description", "extra_text", "button_text"],
    "loc_finder": ["heading", "sub_heading", "button_text", "button_link"],
    "loc_network": ["tag_line", "heading", "highlight", "description", "image_alt"],
    "loc_regions": ["tag_line", "heading", "highlight", "description", "button_text", "button_link"],
    "loc_services": ["tag_line", "heading", "highlight", "description", "background_image"],
    "loc_timezones": ["tag_line", "heading", "highlight", "description", "sub_heading", "extra_text"],
    "loc_steps": ["tag_line", "heading", "highlight", "description", "button_text", "button_link"],
    "loc_events": ["tag_line", "heading", "highlight", "description", "button_text", "item_limit"],
    "loc_contact": ["tag_line", "heading", "highlight", "description", "extra_text"],
    "svc_needs": ["tag_line", "heading", "sub_heading"],
    "svc_help": ["tag_line", "heading", "description", "image", "button_text", "button_link", "button2_text", "button2_link"],
    "svc_included": ["tag_line", "heading", "sub_heading", "extra_text", "description"],
    "svc_steps": ["tag_line", "heading", "sub_heading", "button_text", "button_link"],
    "svc_spotlight": ["tag_line", "heading", "description", "image", "image_alt", "button_text", "button_link"],
    "gal_moments": ["tag_line", "heading", "description", "extra_text"],
    "gal_albums": ["tag_line", "heading", "sub_heading", "extra_text"],
    "gal_prep": ["tag_line", "heading", "description"],
    "gal_share": ["heading", "description", "button_text", "button_link"],
    "gal_modes": ["tag_line", "heading", "description", "button_text", "button_link", "button2_text", "button2_link"],
    "gal_social": ["tag_line", "heading", "sub_heading"],
    "op_what": ["tag_line", "heading", "sub_heading"],
    "op_steps": ["tag_line", "heading", "sub_heading", "button_text", "button_link"],
    "op_grid": ["tag_line", "heading", "sub_heading", "extra_text"],
    "op_receive": ["tag_line", "heading", "sub_heading", "extra_text", "description"],
    "op_time": ["tag_line", "heading", "description", "extra_text", "button_text", "button_link"],
    "op_prepare": ["tag_line", "heading", "sub_heading"],
    "op_compare": ["tag_line", "heading", "sub_heading", "button_text", "button_link", "button2_text", "button2_link"],
    "op_events": ["tag_line", "heading", "description", "button_text", "button_link"],
    "ev_featured": ["tag_line", "heading", "sub_heading"],
    "ev_open": ["tag_line", "heading", "sub_heading", "extra_text", "button_text", "button_link"],
    "ev_notify": ["tag_line", "heading", "description", "button_text"],
    "mn_library": ["tag_line", "heading", "sub_heading", "extra_text"],
    "mn_days": ["tag_line", "heading", "sub_heading", "extra_text"],
    "mn_ritual": ["tag_line", "heading", "sub_heading"],
    "ev_steps": ["tag_line", "heading", "sub_heading", "button_text", "button_link"],
    "ev_receive": ["tag_line", "heading", "sub_heading"],
    "ev_time": ["tag_line", "heading", "description", "extra_text", "button_text", "button_link"],
    "mn_basics": ["tag_line", "heading", "sub_heading"],
    "mn_steps": ["tag_line", "heading", "sub_heading"],
    "mn_learn": ["tag_line", "heading", "sub_heading"],
}
# What the "items" list means for designs that have one.
SECTION_ITEM_HINTS = {
    "intro_split": "Icon features beside the text: icon + title + short text.",
    "card_grid": "One item per card: image, title, short text, button text + link.",
    "info_cards": "One item per card: image, icon, title, short text.",
    "banner_cta": "Small chips on the banner: title only (icon optional).",
    "stats": "One item per counter: number in “Number / value”, label in “Title”.",
    "feature_boxes": "One item per red box: icon, title, short text.",
    "pricing_split": "Tick points in the price panel: title only.",
    "checklist_split": "One item per tick-list line: title (short text optional).",
    "topic_split": "One item per box: icon + title (e.g. “Naming ceremony (Namakaranam pooja)”). Two boxes per row.",
    "topic_list": "One item per bullet line: title only.",
    "occasion_banner": "One item per small tile: icon + title (e.g. Navaratri Pooja). Add a link to open a page.",
    "type_cards": "One item per card: image, title (e.g. “1. Aavarthana Kumbabhishekam”), short text, link for More Info.",
    "process_steps": "One item per step, in order: image + title. Steps are numbered automatically.",
}
SECTION_CONTENT_NOTES = {
    "contact_cards": "This design shows the address, phone and email from Website Settings → Contact Details.",
    "reviews": "Reviews come from “Google Reviews / Testimonials”.",
    "videos": "Videos come from the “Videos” menu.",
    "gallery_grid": "Photos come from the “Gallery Photos” menu.",
    "map": "The map comes from Website Settings → Contact Details → Google Map embed link.",
    "page_intro": "Wrap words in **double stars** to show them bold red, e.g. **Pooja service Online**. "
                  "“Highlighted heading words” go on a second line.",
    "enquiry_split": "The enquiry form is added automatically. “Extra text” pre-fills the Pooja Name box (e.g. Kumbabhishekam).",
    "featured_services": "Services come from the Services menu (choose a category below, or leave empty for featured ones).",
    "loc_finder": "“Main heading” = label above the search box, “Sub heading” = placeholder in the box. Items = quick "
                  "chips under the box (title = place to search). A WhatsApp button is added from Website Settings.",
    "loc_network": "One item per counter: icon, label in “Title”, number in “Number / value”. Type {regions}, {locations} "
                   "or {services} to count them from the data, or {ist} for a live India clock. The map pins come from "
                   "Locations – Countries (map pin longitude / latitude). “Picture description” = map alt text.",
    "loc_regions": "Regions and cities come from Locations – Countries / Cities (region intro, in-person tick, time zone). "
                   "The button shows when a search finds nothing.",
    "loc_services": "One item per card: icon, title, short text, link (and an optional image).",
    "loc_timezones": "One item per table row: “Title” = places, “Short text” = difference in standard time, “Number / "
                     "value” = difference in local summer time. “Sub heading” = note under the table, “Extra text” = the "
                     "time pre-filled in the finder (e.g. 07:00). Cities in the finder come from Locations – Cities (time zone).",
    "loc_steps": "One item per step: icon, title, short text (numbered automatically).",
    "loc_events": "Cards come from the Events menu. “Button text” is shown on each card. “Maximum items” limits the cards.",
    "loc_contact": "Phones, WhatsApp, email and address come from Website Settings. “Extra text” = label above the "
                   "address (empty = address not shown).",
    "svc_needs": "One item per tile: icon, title, short text, “Button text” = category name shown on the tile, "
                 "link = the list filtered by that category, e.g. ?category=navagraha-homams#all-services",
    "svc_help": "No items. Buttons: type whatsapp as a link to open a WhatsApp chat.",
    "svc_included": "One item per card: icon, title, short text. “Extra text” = heading of the pricing box, "
                    "“Paragraph text” = the pricing box text.",
    "svc_steps": "One item per step: icon, title, short text (numbered automatically).",
    "svc_spotlight": "Items = the small chips under the text (e.g. months). Leave empty for none.",
    "gal_moments": "One item per counter: icon, title (label), “Number / value” (e.g. 2585 or 50+). "
                   "“Extra text” = small note under the counters.",
    "gal_albums": "One item per album card: image, title, short text, alt text, “Button text” + link (the matching "
                  "service page). “Number / value” = chip on the photo (e.g. Album). “Extra text” = text on the last "
                  "“more albums soon” card (empty = no such card).",
    "gal_prep": "One item per card: image, title, alt text. A card is only shown once it has a photo; with no photos "
                "the whole section stays hidden.",
    "gal_share": "No items. Type whatsapp as the button link to open a WhatsApp chat.",
    "gal_modes": "Two items, one per card: icon, title, short text.",
    "gal_social": "No items: the links come from Website Settings → Social Media Links.",
    "op_what": "Three items, one per card: icon, title, short text.",
    "op_grid": "No items. “Extra text” = the small line under a “Price on Request” card. The pooja cards come from admin → Services "
               "(services set to Online or Online & In person).",
    "op_receive": "One item per row: icon, title, short text. “Extra text” = heading of the side box for families outside India, "
                  "“Description” = its text (one point per line). The Prasadam line in that box comes from Website Settings.",
    "op_prepare": "One item per card: icon, title, short text.",
    "op_compare": "One item per row: title = the row name; short text = two lines, the ONLINE answer on the first line "
                  "and the IN PERSON answer on the second.",
    "op_events": "No items.",
    "ev_featured": "No items. Shows the first visible event (admin → Upcoming Events); its card text is the event's “Short text on the event card”.",
    "ev_open": "No items. Shows every visible event after the first. “Extra text” = the note shown when no event is open; "
               "the button (e.g. Notify Me → #notify) appears under that note.",
    "ev_notify": "No items. The form sends Name, WhatsApp number or email and Country to admin → Contact Enquiries. "
                 "“Button text” = the form button.",
    "mn_library": "No items. The cards are the visible mantras (admin → Mantras); each card uses the mantra's “Line on the Mantra Library card”. "
                  "“Extra text” = an optional note under the cards.",
    "mn_days": "One item per row: title = the day, short text = the deity, link = optional mantra page (e.g. /mantras/shiva-ashtothram-mantra/). "
               "“Extra text” = the note under the table.",
    "ev_steps": "One item per step, in order: icon, title, short text. The step number is added for you. Optional button under the path.",
    "ev_receive": "Four items work best (two each side of the seal): icon, title, short text.",
    "ev_time": "One item per city clock: title = city, short text = its gap with India, Number / value = the time zone "
               "(e.g. America/New_York, Europe/London, Asia/Dubai). “Extra text” = the small note under the clocks.",
    "mn_basics": "One item per palm-leaf card: icon, title, short text.",
    "mn_steps": "One item per bead, in order: icon, title, short text. The step number is added for you.",
    "mn_learn": "One item per pillar card: icon, title, short text.",
    "mn_ritual": "One item per row: title = the mantra, short text = the related ritual, button text + link = where it goes (a service page).",
    "op_time": "Optional items: title = city or zone, short text = its gap with India (e.g. 10 h 30 min behind India), shown as a list. "
               "The live clock's city list comes from admin → Locations → Cities.",
    "op_steps": "One item per step: icon, title, short text. Optional button under the steps.",
    "simple_cta": "Optional second button (e.g. Chat on WhatsApp – type whatsapp as its link).",
}


class SectionLinkInline(admin.TabularInline):
    model = Section
    extra = 0
    fields = ("order", "preview", "design", "heading_text", "is_active", "edit_link")
    readonly_fields = ("preview", "design", "heading_text", "edit_link")
    show_change_link = False
    verbose_name = "Section"
    verbose_name_plural = "Sections on this page – top to bottom"
    classes = ("page-sections",)

    def has_add_permission(self, request, obj=None):
        return False  # new sections are added with the “Add a section” button, which opens the full form

    @admin.display(description="Image")
    def preview(self, obj):
        return thumb(obj.image or obj.background_image, 40)

    @admin.display(description="Design")
    def design(self, obj):
        return obj.get_layout_display().split(" (")[0]

    @admin.display(description="Heading")
    def heading_text(self, obj):
        text = " ".join(t for t in (obj.heading, obj.highlight) if t) or obj.admin_label or "(no heading)"
        return text if len(text) < 70 else text[:68] + "…"

    @admin.display(description="")
    def edit_link(self, obj):
        return format_html('<a class="button" href="{}">Edit section</a>', reverse("admin:core_section_change", args=[obj.pk]))


# --------------------------------------------------------------- Words & labels (every fixed text of a page)
LIST_HELP = ("A list: one item per line. Parts of an item are separated by | (e.g. icon | title | text) – keep the "
             "same number of parts.")


class WordingForm(forms.ModelForm):
    class Meta:
        model = Wording
        fields = ("text",)
        widgets = {"text": forms.Textarea(attrs={"rows": 2, "style": "width:100%;min-width:320px;font-size:15px"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        text = self.instance.text or ""
        lines = text.count("\n") + 1 + len(text) // 90
        self.fields["text"].widget.attrs["rows"] = max(1, min(lines, 14))
        self.fields["text"].label = "Text on the website"
        self.fields["text"].help_text = ""


class WordingInline(admin.TabularInline):
    model = Wording
    form = WordingForm
    extra = 0
    can_delete = False
    fields = ("original", "text", "state")
    readonly_fields = ("original", "state")
    verbose_name = "Text"
    verbose_name_plural = "Words & labels on this page – headings, buttons, notes, lists and messages (top to bottom)"
    classes = ("page-wordings",)

    def has_add_permission(self, request, obj=None):
        return False   # texts come from the website itself – see manage.py sync_wording

    @admin.display(description="Original wording")
    def original(self, obj):
        from django.template.defaultfilters import linebreaksbr
        hints = []
        if obj.is_list:
            hints.append(LIST_HELP + " " + (obj.help or ""))
        if "{" in obj.default:
            hints.append("Words in {curly brackets} are filled in automatically – keep them.")
        if "[" in obj.default:
            hints.append("[Square brackets] = shown only when it applies.")
        return format_html('<div style="max-width:430px;color:var(--body-quiet-color,#666)">{}</div>{}',
                           linebreaksbr(obj.default),
                           format_html('<div style="font-size:12px;margin-top:6px;color:#8a5a00">{}</div>', " ".join(hints))
                           if hints else "")

    @admin.display(description="")
    def state(self, obj):
        if obj.pk and obj.is_changed:
            return format_html('<span style="color:#1e7e34;font-weight:600;white-space:nowrap">✓ Edited</span>')
        return ""


@admin.register(Wording)
class WordingAdmin(admin.ModelAdmin):
    """Search every text on the website in one place (also shown on each page's own edit screen)."""
    form = WordingForm
    list_display = ("short_original", "short_text", "page", "edited")
    list_filter = ("page",)
    search_fields = ("key", "text", "default")
    list_per_page = 50
    fields = ("page_link", "original", "text")
    readonly_fields = ("page_link", "original")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Original wording")
    def short_original(self, obj):
        return obj.key if len(obj.key) < 80 else obj.key[:78] + "…"

    @admin.display(description="Text on the website")
    def short_text(self, obj):
        t = " ".join(obj.text.split())
        return t if len(t) < 80 else t[:78] + "…"

    @admin.display(description="Edited", boolean=True)
    def edited(self, obj):
        return obj.is_changed

    @admin.display(description="Page")
    def page_link(self, obj):
        return format_html('<a href="{}#wordings-group">{}</a> – all texts of this page',
                           reverse("admin:core_page_change", args=[obj.page_id]), obj.page.title)

    original = WordingInline.original


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title", "banner_thumb", "web_link", "edit_sections", "show_in_menu", "menu_order", "is_active")
    list_display_links = ("title",)
    list_editable = ("show_in_menu", "menu_order", "is_active")
    search_fields = ("title", "slug")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [SectionLinkInline, WordingInline]
    save_on_top = True
    ordering = ("menu_order", "id")
    fieldsets = (
        ("Page", {"fields": ("title", "slug", "is_active")}),
        ("Top Banner", {"fields": ("banner_tag", "banner_title", "banner_highlight", "banner_subtitle", ("banner_button_text", "banner_button_link"),
                                   ("banner_button2_text", "banner_button2_link"), ("banner_image", "banner_preview"), "banner_image_alt")}),
        ("Menu", {"fields": ("menu_title", "show_in_menu", "show_in_footer", "menu_order"), "classes": ("collapse",)}),
        ("SEO (Google search)", {"fields": ("meta_title", "meta_description", "meta_keywords"), "classes": ("collapse",)}),
    )
    readonly_fields = ("banner_preview", "text_page_info")

    def get_prepopulated_fields(self, request, obj=None):
        return {} if obj and obj.is_system else self.prepopulated_fields

    def get_fieldsets(self, request, obj=None):
        if obj and obj.is_text_page:   # holds only texts shared by many pages – no banner, menu or sections
            return (("About these texts", {"fields": ("text_page_info",)}),)
        return self.fieldsets

    def get_inlines(self, request, obj):
        if obj is None:
            return [SectionLinkInline]
        return [WordingInline] if obj.is_text_page else [SectionLinkInline, WordingInline]

    @admin.display(description="")
    def text_page_info(self, obj):
        return format_html('<div style="font-size:15px;max-width:760px">{}<br><a href="{}" target="_blank">See an example page ↗</a>'
                           '<br><br>Change a text in the right-hand box and press Save. The left column shows the '
                           'original wording, so you can always copy it back.</div>', obj.text_page_note, obj.get_absolute_url())

    def get_readonly_fields(self, request, obj=None):
        # Built-in pages must keep their web address, or their link breaks.
        return self.readonly_fields + (("slug",) if obj and obj.is_system else ())

    @admin.display(description="Banner")
    def banner_thumb(self, obj):
        return thumb(obj.banner_image, 40)

    @admin.display(description="Current banner")
    def banner_preview(self, obj):
        return thumb(obj.banner_image, 70)

    @admin.display(description="Open page")
    def web_link(self, obj):
        url = obj.get_absolute_url()
        return format_html('<a href="{}" target="_blank">{} ↗</a>', url, url)

    @admin.display(description="Edit")
    def edit_sections(self, obj):
        url = reverse("admin:core_page_change", args=[obj.pk])
        if obj.is_text_page:
            return format_html('<a class="button" href="{}">✎ Edit {} texts</a>', url, obj.wordings.count())
        return format_html('<a class="button" href="{}">✎ Edit page, {} sections & {} texts</a>', url,
                           obj.sections.count(), obj.wordings.count())


class SectionItemInline(admin.StackedInline):
    model = SectionItem
    extra = 0
    fields = (("title", "value"), "description", ("icon", "image"), "image_alt", ("button_text", "link"), ("order", "is_active"))
    classes = ("section-items",)


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("__str__", "page", "layout_name", "image_thumb", "order", "is_active")
    list_display_links = ("__str__",)
    list_editable = ("order", "is_active")
    list_filter = ("page", "layout", "is_active")
    list_select_related = ("page",)
    search_fields = ("heading", "admin_label", "description")
    ordering = ("page__menu_order", "page", "order", "id")
    inlines = [SectionItemInline]
    save_on_top = True
    fieldsets = (
        ("Where is this section shown?", {"fields": ("page", "layout", ("order", "is_active"), "admin_label")}),
        ("Headings & Text", {"fields": ("tag_line", "heading", "highlight", "sub_heading", "description", "extra_text")}),
        ("Images", {"fields": (("image", "image_preview"), "image_alt", "image_2", "background_image", "image_position")}),
        ("Buttons", {"fields": (("button_text", "button_link"), ("button2_text", "button2_link"))}),
        ("Services list options", {"fields": ("service_category", "item_limit")}),
    )
    readonly_fields = ("image_preview",)

    def render_change_form(self, request, context, *args, **kwargs):
        context.update({"section_fields": SECTION_FIELDS, "section_item_hints": SECTION_ITEM_HINTS,
                        "section_content_notes": SECTION_CONTENT_NOTES})
        obj = kwargs.get("obj")
        page_id = obj.page_id if obj else request.GET.get("page")
        context["back_page"] = Page.objects.filter(pk=page_id).first() if page_id else None
        return super().render_change_form(request, context, *args, **kwargs)

    def get_changeform_initial_data(self, request):
        data = super().get_changeform_initial_data(request)
        page_id = request.GET.get("page")
        if page_id:
            last = Section.objects.filter(page_id=page_id).order_by("-order").first()
            data["order"] = (last.order + 1) if last else 1
        return data

    def _back_to_page(self, request, obj, default):
        # “Save” returns to the page's section list; “Save and continue / add another” behave as usual.
        if any(k in request.POST for k in ("_continue", "_addanother", "_saveasnew")) or "_popup" in request.POST:
            return default
        return redirect(reverse("admin:core_page_change", args=[obj.page_id]))

    def response_add(self, request, obj, post_url_continue=None):
        return self._back_to_page(request, obj, super().response_add(request, obj, post_url_continue))

    def response_change(self, request, obj):
        return self._back_to_page(request, obj, super().response_change(request, obj))

    def delete_model(self, request, obj):
        request._section_page_id = obj.page_id
        super().delete_model(request, obj)

    def response_delete(self, request, obj_display, obj_id):
        page_id = getattr(request, "_section_page_id", None)
        if page_id:
            return redirect(reverse("admin:core_page_change", args=[page_id]))
        return super().response_delete(request, obj_display, obj_id)

    @admin.display(description="Design")
    def layout_name(self, obj):
        return obj.get_layout_display().split(" (")[0]

    @admin.display(description="Image")
    def image_thumb(self, obj):
        return thumb(obj.image or obj.background_image, 40)

    @admin.display(description="Current image")
    def image_preview(self, obj):
        return thumb(obj.image, 90)


# --------------------------------------------------------------- Home slider & collections
@admin.register(HeroSlide)
class HeroSlideAdmin(admin.ModelAdmin):
    list_display = ("title", "image_thumb", "layout", "button_text", "order", "is_active")
    list_editable = ("order", "is_active")

    @admin.display(description="Image")
    def image_thumb(self, obj):
        return thumb(obj.image)


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "rating", "short_review", "time_label", "order", "is_active")
    list_editable = ("order", "is_active")

    @admin.display(description="Review")
    def short_review(self, obj):
        return (obj.review[:80] + "…") if len(obj.review) > 80 else obj.review


@admin.register(VideoSection)
class VideoSectionAdmin(admin.ModelAdmin):
    """On / off switch for the whole video block on the Home page and on the Gallery page."""
    list_display = ("page_name", "heading", "video_count", "is_active")
    list_display_links = ("heading",)
    list_editable = ("is_active",)
    fields = ("page_name", "tag_line", "heading", "sub_heading", "is_active")
    readonly_fields = ("page_name",)

    def get_queryset(self, request):
        return super().get_queryset(request).filter(layout="videos").select_related("page")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        if db_field.name == "is_active" and field:
            field.label = "Show on website"
        return field

    @admin.display(description="Page", ordering="page__order")
    def page_name(self, obj):
        return obj.page.title

    @admin.display(description="Videos in it")
    def video_count(self, obj):
        qs = Video.objects.filter(is_active=True)
        qs = qs.filter(show_on_gallery=True) if obj.page.slug == "gallery" else qs.filter(show_on_home=True)
        url = reverse("admin:core_video_changelist")
        return format_html('<a href="{}">{} video(s)</a>', url, qs.count())

    def changelist_view(self, request, extra_context=None):
        extra_context = {**(extra_context or {}), "title": "Video sections – tick “Visible” to show on the website, untick to hide"}
        return super().changelist_view(request, extra_context)


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("title", "image_thumb", "youtube_url", "show_on_home", "show_on_gallery", "order", "is_active")
    list_editable = ("show_on_home", "show_on_gallery", "order", "is_active")
    fieldsets = (
        ("Video", {"fields": ("title", "label", "youtube_url", "video_file", "thumbnail", "thumbnail_alt")}),
        ("Where to show", {"fields": ("show_on_home", "show_on_gallery", "order", "is_active"),
                           "description": "To hide the whole video section on Home or Gallery, use "
                                          "“Videos – Show / hide sections” in the admin menu."}),
    )

    @admin.display(description="Cover")
    def image_thumb(self, obj):
        return thumb(obj.thumbnail)


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    # no "big tile" choice: the Gallery page sets tile sizes itself (groups of 5, see static/js/seo.js)
    list_display = ("__str__", "image_thumb", "category", "order", "is_active")
    list_editable = ("category", "order", "is_active")
    list_filter = ("category", "is_active")
    fields = ("image", "title", "alt_text", "category", "book_link", ("order", "is_active"))

    @admin.display(description="Photo")
    def image_thumb(self, obj):
        return thumb(obj.image)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "image_thumb", "event_type", "start_date", "end_date", "order", "is_active")
    list_editable = ("order", "is_active")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ("service",)
    fieldsets = (
        ("Event", {"fields": ("title", "slug", "event_type", "image", "card_text", "description")}),
        ("Dates & Venue", {"fields": (("start_date", "end_date"), "venue")}),
        ("Booking button", {"fields": ("service", "button_text")}),
        ("Display", {"fields": ("order", "is_active")}),
    )

    @admin.display(description="Image")
    def image_thumb(self, obj):
        return thumb(obj.image)


@admin.register(Mantra)
class MantraAdmin(admin.ModelAdmin):
    list_display = ("name", "image_thumb", "deity", "order", "is_active")
    list_editable = ("order", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    fieldsets = (
        ("Mantra card", {"fields": ("name", "slug", "deity", "image", "card_text", "short_description")}),
        ("About box (top of the mantra page)", {"fields": ("about_heading", "meaning")}),
        ("Mantra verses – English / Tamil / Hindi tabs", {
            "description": "Type the verses in English, one per line, and save. Tamil and Hindi are created automatically.",
            "fields": ("content", "auto_translate", "content_tamil", "content_hindi", "audio_file")}),
        ("Display", {"fields": ("order", "is_active")}),
    )

    @admin.display(description="Image")
    def image_thumb(self, obj):
        return thumb(obj.image)


# --------------------------------------------------------------- Locations
# Dropdown of time zones for the Locations page clocks / ritual-time finder (label → IANA name)
TIME_ZONE_CHOICES = [("", "— No clock —")] + [(tz, label) for label, tz in [
    ("India – IST (Chennai, Bengaluru, Hyderabad…)", "Asia/Kolkata"),
    ("USA – Eastern (New York, New Jersey, Florida, Miami)", "America/New_York"),
    ("USA – Eastern, Michigan (Detroit)", "America/Detroit"),
    ("USA – Central (Chicago, Texas)", "America/Chicago"),
    ("USA – Mountain (Denver)", "America/Denver"),
    ("USA – Arizona (no clock change)", "America/Phoenix"),
    ("USA – Pacific (California, Los Angeles, Seattle)", "America/Los_Angeles"),
    ("Canada – Eastern (Toronto, Ottawa)", "America/Toronto"),
    ("Canada – Pacific (Vancouver)", "America/Vancouver"),
    ("Canada – Mountain (Calgary)", "America/Edmonton"),
    ("UK (London, Manchester, Birmingham)", "Europe/London"),
    ("Ireland (Dublin)", "Europe/Dublin"),
    ("Germany", "Europe/Berlin"), ("France", "Europe/Paris"), ("Netherlands", "Europe/Amsterdam"),
    ("Switzerland", "Europe/Zurich"), ("Italy", "Europe/Rome"), ("Sweden", "Europe/Stockholm"),
    ("UAE (Dubai, Abu Dhabi)", "Asia/Dubai"), ("Qatar (Doha)", "Asia/Qatar"), ("Oman (Muscat)", "Asia/Muscat"),
    ("Kuwait", "Asia/Kuwait"), ("Saudi Arabia (Riyadh)", "Asia/Riyadh"), ("Bahrain", "Asia/Bahrain"),
    ("Singapore", "Asia/Singapore"), ("Malaysia (Kuala Lumpur)", "Asia/Kuala_Lumpur"),
    ("Sri Lanka (Colombo)", "Asia/Colombo"), ("Nepal (Kathmandu)", "Asia/Kathmandu"),
    ("Australia – Sydney", "Australia/Sydney"), ("Australia – Melbourne", "Australia/Melbourne"),
    ("Australia – Brisbane (no clock change)", "Australia/Brisbane"), ("Australia – Adelaide", "Australia/Adelaide"),
    ("Australia – Perth (no clock change)", "Australia/Perth"), ("New Zealand (Auckland)", "Pacific/Auckland"),
    ("South Africa (Johannesburg)", "Africa/Johannesburg"), ("Kenya (Nairobi)", "Africa/Nairobi"),
    ("Mauritius", "Indian/Mauritius"), ("Fiji", "Pacific/Fiji"),
]]

# Dropdown that places a region's pin on the Locations map (fills longitude / latitude)
MAP_PIN_PRESETS = {
    "USA": ("USA", -96, 39), "CA": ("Canada", -98, 56), "UK": ("United Kingdom", -2, 53.5), "EU": ("Europe", 9, 48),
    "IN": ("India – Chennai", 80.3, 13.1), "UAE": ("UAE", 54.4, 24.5), "QA": ("Qatar", 51.2, 25.3), "SG": ("Singapore", 103.8, 1.4), "MY": ("Malaysia", 101.7, 3.6),
    "AU": ("Australia", 134, -26), "NZ": ("New Zealand", 174, -41), "LK": ("Sri Lanka", 80.7, 7.9),
    "ZA": ("South Africa", 25, -29), "KE": ("East Africa", 37, -1), "MU": ("Mauritius", 57.5, -20.2),
    "JP": ("Japan", 138, 36), "HK": ("Hong Kong", 114.2, 22.3), "FJ": ("Fiji", 178, -18), "BR": ("South America", -55, -12),
}


class CityAdminForm(forms.ModelForm):
    time_zone = forms.ChoiceField(label="Time zone", required=False, choices=TIME_ZONE_CHOICES,
                                  help_text="Shows this place's live local time and fills the ritual-time finder on the Locations page.")

    class Meta:
        model = City
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        current = self.initial.get("time_zone") or getattr(self.instance, "time_zone", "")
        if current and current not in dict(TIME_ZONE_CHOICES):   # keep a zone typed in earlier
            self.fields["time_zone"].choices = TIME_ZONE_CHOICES + [(current, current)]


class CountryAdminForm(forms.ModelForm):
    map_pin = forms.ChoiceField(
        label="Map pin position", required=False,
        choices=[("", "— Keep / type the numbers below —")] + [(k, v[0]) for k, v in MAP_PIN_PRESETS.items()],
        help_text="Pick a place to put this region's gold pin on the Locations map and banner globe. "
                  "Or leave this empty and type your own longitude / latitude.")

    class Meta:
        model = Country
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        lon, lat = getattr(self.instance, "map_longitude", None), getattr(self.instance, "map_latitude", None)
        for key, (_, plon, plat) in MAP_PIN_PRESETS.items():
            if lon == plon and lat == plat:
                self.initial["map_pin"] = key

    def clean(self):
        data = super().clean()
        key = data.get("map_pin")
        if key in MAP_PIN_PRESETS:
            _, data["map_longitude"], data["map_latitude"] = MAP_PIN_PRESETS[key]
            self.instance.map_longitude, self.instance.map_latitude = data["map_longitude"], data["map_latitude"]
        return data


class CityInline(admin.TabularInline):
    model = City
    form = CityAdminForm
    extra = 0
    fields = ("name", "code", "time_zone", "in_person_available", "order", "is_active")
    show_change_link = True


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    form = CountryAdminForm
    list_display = ("name", "code", "page_link", "city_count", "service_count", "order", "is_active")
    list_editable = ("order", "is_active")
    inlines = [CityInline]
    filter_horizontal = ("services",)
    fieldsets = (
        ("Country", {"fields": ("name", "code", "intro", "map_pin", ("map_longitude", "map_latitude"), ("order", "is_active"))}),
        ("Country page", {
            "fields": ("slug", "page_heading", "banner_subtitle", "banner_image", "banner_image_alt", "content",
                       "meta_title", "meta_description"),
            "description": "The country's own page, e.g. /locations/usa/. It also shows the time zones of this country's cities, "
                           "how online pooja works, Sankalpam details, payment methods and Prasadam delivery (from Website Settings)."}),
        ("Services available in this country", {
            "fields": ("services",),
            "description": "Move services to the right box to show only those in this country. "
                           "Leave the right box empty to show ALL services. "
                           "You can also choose countries on each service's own edit page.",
        }),
    )

    @admin.display(description="Country page")
    def page_link(self, obj):
        return format_html('<a href="{0}" target="_blank">{0}</a>', obj.get_absolute_url()) if obj.slug else "—"

    @admin.display(description="Cities")
    def city_count(self, obj):
        return obj.cities.count()

    @admin.display(description="Services")
    def service_count(self, obj):
        n = obj.services.count()
        return n if n else "All"


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    form = CityAdminForm
    list_display = ("name", "country", "code", "time_zone", "in_person_available", "order", "is_active")
    list_editable = ("in_person_available", "order", "is_active")
    list_filter = ("country", "in_person_available")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("services",)
    fieldsets = (
        ("Location", {"fields": ("country", "name", "code", "slug", ("order", "is_active"), "in_person_available", "time_zone")}),
        ("Location page content", {"fields": ("banner_image", "heading", "intro", "content")}),
        ("Services shown on this location page", {"fields": ("services",)}),
    )


# --------------------------------------------------------------- Enquiries
@admin.register(ContactEnquiry)
class ContactEnquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email", "pooja_name", "preferred_date", "status", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "created_at")
    search_fields = ("name", "phone", "email", "pooja_name")
    actions = ["export_csv"]
    readonly_fields = ("name", "phone", "email", "pooja_name", "preferred_date", "message", "created_at")

    @admin.action(description="Export selected enquiries to Excel (colour)")
    def export_csv(self, request, queryset):
        from .exports import excel_response, local
        return excel_response("enquiries", ["Received on", "Name", "Phone", "Email", "Pooja / Homam wanted", "Preferred date",
                                          "Message", "Status", "Your notes"],
                            ([local(e.created_at), e.name, e.phone, e.email, e.pooja_name,
                              e.preferred_date.strftime("%d-%m-%Y") if e.preferred_date else "", e.message,
                              e.get_status_display(), e.admin_notes] for e in queryset.order_by("-created_at")))
    fieldsets = (
        ("Enquiry from website", {"fields": ("name", "phone", "email", "pooja_name", "preferred_date", "message", "created_at")}),
        ("Follow-up", {"fields": ("status", "admin_notes")}),
    )

    def has_add_permission(self, request):
        return False


@admin.register(PolicyPage)
class PolicyPageAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "show_in_footer", "footer_order", "is_active", "last_updated")
    list_editable = ("show_in_footer", "footer_order", "is_active")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (None, {"fields": ("title", "slug", "intro", "content", "last_updated")}),
        ("Footer", {"fields": ("show_in_footer", "footer_order", "is_active"),
                    "description": "Linked at the bottom of the footer; opens in a popup on the same page."}),
    )
