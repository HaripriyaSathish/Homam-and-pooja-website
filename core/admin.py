import types

from django import forms
from django.contrib import admin, messages
from django.shortcuts import redirect
from django.urls import path, reverse
from django.utils.html import format_html

from .models import (OldAddress, PolicyPage, City, ContactEnquiry, Country, Event, GalleryImage, HeroSlide, Mantra, Page, Section,
                     SectionItem, SiteSettings, Testimonial, Video, VideoSection)


def thumb(image, size=60):
    if image:
        return format_html('<img src="{}" style="height:{}px;width:auto;border-radius:6px;object-fit:cover">', image.url, size)
    return "—"


# --------------------------------------------------------------- Menu order on the admin home page
MODEL_ORDER = [
    # 1. Website content
    "SiteSettings", "Page", "Section", "HeroSlide", "Testimonial", "VideoSection", "Video", "GalleryImage", "Event", "Mantra",
    "Country", "City", "ContactEnquiry",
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

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        # the small words are stored as long text (the settings row is full) but edited in one-line boxes
        if db_field.name.startswith("word_") or (db_field.name.startswith("pay_") and db_field.name.endswith("_label")):
            kwargs["widget"] = forms.TextInput(attrs={"size": 70})
        return super().formfield_for_dbfield(db_field, request, **kwargs)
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
                                                  ("rate_usd", "rate_gbp", "rate_sgd"), ("rate_aud", "rate_cad", "rate_aed", "rate_myr")),
                                       "description": "Prices are entered in ₹. Visitors can switch to $, £, S$, A$, C$, AED or RM in the top bar; "
                                                      "payment is always taken in ₹ (INR)."}),
        ("Overseas Customers: Payment Methods", {
            "fields": (("pay_international_cards", "pay_international_cards_label"), ("pay_upi", "pay_upi_label"), ("pay_indian_cards", "pay_indian_cards_label"), ("pay_netbanking", "pay_netbanking_label"), ("pay_paypal", "pay_paypal_label"), "payment_note"),
            "description": "Shown on country pages, city pages, the Online Pooja page and service pages. "
                           "Tick only what your Cashfree account really accepts."}),
        ("Overseas Customers: Prasadam Delivery", {
            "fields": ("prasadam_shipping", "prasadam_countries", "prasadam_items", ("prasadam_days_india", "prasadam_days_abroad"),
                       "prasadam_cost", "prasadam_note", "prasadam_abroad_text"),
            "description": "Fields marked TO CONFIRM hold rough values for now. Please check them before the website goes live."}),
        ("Background pattern & decorative pictures", {"fields": ("pattern_image", "pattern_preview", "deco_corner_left", "deco_corner_right", "deco_lamp_left", "deco_lamp_right", "deco_deepam", "deco_gopuram", "deco_gopuram_side"),
            "description": "The small decorative pictures used around the site. Upload a picture to replace one everywhere it is used; "
                           "clear it to go back to the original. PNG or WebP with a see-through background works best."}),
        ("Small words used on every page", {"fields": ("word_ist", "word_ist_hint", "word_local", "word_local_hint", "word_currency", "word_fx_note", "word_fx_cards", "word_menu", "word_menu_sub", "word_open_menu", "word_cart", "word_call", "word_whatsapp", "word_chat", "word_call_hint", "word_back_top", "word_home", "word_breadcrumb", "word_slide", "word_facebook", "word_x", "word_instagram", "word_linkedin", "word_youtube", "word_prev_slide", "word_next_slide", "word_viewer_close", "word_viewer_prev", "word_viewer_next", "word_join_live", "word_all_locations", "word_city_one", "word_city_many", "word_services_online", "word_stat_behind", "word_stat_ahead", "word_stat_same", "word_t_same", "word_t_behind", "word_t_ahead", "word_t_hour", "word_t_hours", "word_t_evening", "word_t_next_day", "word_last_updated", "word_min_read", "word_language", "word_quick_links", "word_online_link", "word_more_links", "word_contact", "word_social", "word_adding", "word_added", "word_added_note", "word_added_page", "word_view_cart"),
            "classes": ("collapse",),
            "description": "The small words in the top bar, the menu, the round buttons and the footer – the same on every page. "
                           "In the note, {currency} is replaced by the chosen currency."}),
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
    readonly_fields = ("logo_preview", "footer_logo_preview", "favicon_preview", "pattern_preview", "smtp_status", "test_email_button")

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

    @admin.display(description="Now showing")
    def pattern_preview(self, obj):
        from django.templatetags.static import static
        url = obj.pattern_image.url if obj and obj.pattern_image else static("img/stats-mandala.webp")
        return format_html('<img src="{}" style="width:140px;height:140px;object-fit:contain;background:#fbf6ec;'
                           'border-radius:8px;padding:6px" alt=""><br><small>{}</small>', url,
                           "Your picture" if obj and obj.pattern_image else "Now showing: the original pattern")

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
    "faq": ["tag_line", "heading", "sub_heading"],
    "intro_split": ["tag_line", "heading", "highlight", "description", "image", "image_position", "button_text", "button_link"],
    "card_grid": ["tag_line", "heading", "sub_heading"],
    "info_cards": ["tag_line", "heading", "sub_heading"],
    "banner_cta": ["heading", "highlight", "description", "background_image", "button_text", "button_link"],
    "stats": ["heading", "background_image", "sub_heading"],
    "feature_boxes": ["tag_line", "heading", "sub_heading", "description", "image"],
    "pricing_split": ["tag_line", "heading", "highlight", "description", "extra_text", "image", "image_2",
                      "button_text", "button_link", "button2_text"],
    "videos": ["tag_line", "heading", "sub_heading", "button_text", "button_link"],
    "reviews": ["heading", "sub_heading", "extra_text"],
    "cta_banner": ["heading", "description", "image", "background_image", "button_text", "button_link"],
    "simple_cta": ["heading", "description", "button_text", "button_link", "button2_text", "button2_link"],
    "who_we_are": ["heading", "description", "sub_heading"],
    "checklist_split": ["heading", "description", "image", "image_position", "button_text", "button_link"],
    "gallery_grid": ["tag_line", "heading", "sub_heading", "button_text"],
    "contact_cards": ["heading"],
    "contact_form": ["heading", "highlight", "description", "image", "button_text"],
    "map": ["heading", "button_text", "sub_heading", "description"],
    "featured_services": ["tag_line", "heading", "sub_heading", "button_text", "button_link", "service_category", "item_limit"],
    "rich_text": ["tag_line", "heading", "sub_heading", "description", "image", "button_text", "button_link"],
    "page_intro": ["heading", "highlight", "description", "image", "image_position", "button_text", "button_link"],
    "topic_split": ["heading", "description", "image", "image_position"],
    "topic_list": ["heading", "description", "image", "image_position"],
    "occasion_banner": ["heading", "description", "image"],
    "type_cards": ["heading", "description"],
    "red_split": ["heading", "description", "image", "image_position"],
    "process_steps": ["heading", "description", "sub_heading", "button_text", "button_link"],
    "enquiry_split": ["heading", "highlight", "description", "extra_text", "button_text"],
    "loc_finder": ["heading", "sub_heading", "button_text", "button_link"],
    "loc_network": ["tag_line", "heading", "highlight", "description", "image_alt"],
    "loc_regions": ["tag_line", "heading", "highlight", "description", "button_text", "button_link"],
    "loc_services": ["tag_line", "heading", "highlight", "description", "background_image"],
    "loc_timezones": ["tag_line", "heading", "highlight", "description", "sub_heading", "extra_text"],
    "loc_steps": ["tag_line", "heading", "highlight", "description", "button_text", "button_link"],
    "loc_events": ["tag_line", "heading", "highlight", "description", "button_text", "item_limit"],
    "loc_contact": ["tag_line", "heading", "highlight", "description", "extra_text"],
    "ct_items": ["heading", "button_text", "button2_text", "tag_line", "sub_heading", "description", "highlight"],
    "ct_summary": ["heading", "tag_line", "sub_heading", "highlight", "extra_text", "description", "button_text"],
    "sv_search": [],
    "sv_filters": [],
    "sv_results": [],
    "sv_card": [],
    "ck_steps": ["heading", "tag_line", "sub_heading", "highlight"],
    "ck_form": ["heading"],
    "ck_summary": ["heading", "tag_line", "highlight", "button2_text", "extra_text", "description", "button_text", "sub_heading"],
    "bl_list": ["sub_heading", "button_text", "extra_text"],
    "bl_post": ["tag_line", "heading", "description", "button_text", "sub_heading", "highlight", "extra_text", "button2_text"],
    "sp_online": ["heading"],
    "sp_inperson": ["heading", "description"],
    "sp_journey": ["heading"],
    "sp_prepare": ["heading"],
    "sp_sankalpam": ["heading", "description"],
    "sp_gift": ["heading", "description", "button_text"],
    "sp_faq": ["heading"],
    "sp_labels": [],
    "cp_ribbon": [],
    "cp_glance": ["heading", "button_text"],
    "cp_time": ["heading", "sub_heading", "description"],
    "cp_online": ["heading", "sub_heading"],
    "cp_sankalpam": ["heading", "description"],
    "cp_payment": ["heading"],
    "cp_prasadam": ["heading", "sub_heading"],
    "cp_popular": ["heading", "sub_heading", "button_text"],
    "cp_cities": ["heading"],
    "cp_faq": ["heading"],
    "cp_others": ["heading"],
    "cp_city_note": ["button_text"],
    "cp_city_others": ["heading", "button_text"],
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
    "ev_featured": ["tag_line", "heading", "sub_heading", "extra_text", "button_text", "button2_text"],
    "ev_open": ["tag_line", "heading", "sub_heading", "extra_text", "button_text", "button_link"],
    "ev_notify": ["tag_line", "heading", "description", "extra_text", "button_text"],
    "mn_library": ["tag_line", "heading", "sub_heading", "extra_text"],
    "mn_days": ["tag_line", "heading", "sub_heading", "extra_text"],
    "mn_ritual": ["tag_line", "heading", "sub_heading"],
    "ev_steps": ["tag_line", "heading", "sub_heading", "extra_text", "button_text", "button_link"],
    "ev_receive": ["tag_line", "heading", "sub_heading", "extra_text", "button2_text"],
    "ev_time": ["tag_line", "heading", "description", "sub_heading", "button2_text", "extra_text", "button_text", "button_link"],
    "mn_basics": ["tag_line", "heading", "sub_heading"],
    "mn_steps": ["tag_line", "heading", "sub_heading"],
    "mn_learn": ["tag_line", "heading", "sub_heading"],
}
# What the "items" list means for designs that have one.
# Field names shown on a section's screen when its design uses a field for something specific.
SECTION_LABELS = {
    "ck_steps": {"heading": "Page title", "tag_line": "Step 1", "sub_heading": "Step 2", "highlight": "Step 3"},
    "ck_form": {"heading": "Box heading"},
    "ck_summary": {"heading": "Box heading", "tag_line": "Chosen place – label", "highlight": "Subtotal",
                   "button2_text": "Additional charges", "extra_text": "Total", "button_text": "Payment button",
                   "description": "Note for other currencies ({currency} = currency, {amount} = amount in ₹)",
                   "sub_heading": "Note under the button"},
    "ct_items": {"heading": "Box heading", "button_text": "Remove button", "button2_text": "Update button",
                 "tag_line": "Continue shopping link", "sub_heading": "Empty cart – heading",
                 "description": "Empty cart – text", "highlight": "Empty cart – button"},
    "ct_summary": {"heading": "Box heading", "tag_line": "Subtotal – one service", "sub_heading": "Subtotal – more services ({count} = number)",
                   "highlight": "Additional charges", "extra_text": "Total", "button_text": "Checkout button",
                   "description": "Note for other currencies ({currency} = currency, {amount} = amount in ₹)"},
    "bl_list": {"sub_heading": "Search box text", "button_text": "“Read More” link on each card",
                "extra_text": "Reading time ({count} = minutes)"},
    "bl_post": {"tag_line": "Back link", "heading": "Booking box – heading", "description": "Booking box – text",
                "button_text": "Booking box – button", "sub_heading": "Side box – services heading",
                "highlight": "Side box – word before a price", "extra_text": "Side box – when the price is hidden",
                "button2_text": "Side box – more articles heading"},
    "pricing_split": {"button2_text": "Label above the price"},
    "reviews": {"extra_text": "Line under the rating ({count} = number of reviews)"},
    "ev_featured": {"extra_text": "Label above the price", "button_text": "Second button (to the event page)",
                    "button2_text": "Event page – back button"},
    "ev_notify": {"extra_text": "Note under the form", "button_text": "Form button"},
    "ev_steps": {"extra_text": "Word before the step number"},
    "ev_receive": {"extra_text": "Seal – big word", "button2_text": "Seal – small line"},
    "ev_time": {"sub_heading": "Middle clock – place", "button2_text": "Middle clock – small line",
                "extra_text": "Note under the clocks"},
}


SECTION_ITEM_HINTS = {
    "sv_search": "The search box at the top of the Services page. label = the small heading, placeholder = grey text in the box, button = the button. One item per word: title = the words shown, Number / value = which one (keep it as it is).",
    "sv_filters": "The filter panel on the Services page and every city page. One item per word: title = the words shown, Number / value = which one (keep it as it is).",
    "sv_results": "Above and under the service cards: heading, count, sort list, no-results box, the “Showing …” line and Prev / Next. {count}, {start}, {end} are numbers filled in. One item per word: title = the words shown, Number / value = which one (keep it as it is).",
    "sv_card": "Words on every service card across the site (Add to Cart, Know More, badges, prices on request). One item per word: title = the words shown, Number / value = which one (keep it as it is).",
    "ck_steps": "No items. The title and the three steps at the top of the checkout page.",
    "ck_form": "One item per form field: title = the label above the box, short text = the grey hint inside it. "
               "Number / value says which field (full_name, email, phone, country, city, address, mode, preferred_date, gotra, "
               "nakshatra, rashi, participant_names, notes, agree = the tick box). Also: online / offline = the two choices of "
               "“Online / Offline”, online_only / in_person_only = the note when only one is possible.",
    "ck_summary": "Items: Number / value qty = the word before the quantity (title).",
    "ct_items": "No items. The words in the Cart Items box.",
    "ct_summary": "No items. The words in the Order Summary box.",
    "bl_list": "No items. These words appear on the Blog page and on every article card (also on service pages).",
    "bl_post": "No items. These words appear on every article page.",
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
    "sp_online": "One item per step: icon, title, short text. " + 'Words you can use: {service_name}, {kind} (homam / pooja / japam), {Kind} (Homam …), {deity}, {deity_names}, {duration}, {priests}, {price}, {best_days}, {payment_methods}, {payment_note}. An item that uses a word with no value for that service (e.g. {deity}) is hidden there. [Square brackets] = shown only when the words inside have a value; [online: text] = shown only for online services. “Number / value” = show only for: online, in person only, in person offered, price shown, price on request, one package (a single fixed package) or package choice (empty = always); these also work in brackets, e.g. [one package: text].',
    "sp_inperson": "No items – the paragraph text is shown. " + 'Words you can use: {service_name}, {kind} (homam / pooja / japam), {Kind} (Homam …), {deity}, {deity_names}, {duration}, {priests}, {price}, {best_days}, {payment_methods}, {payment_note}. An item that uses a word with no value for that service (e.g. {deity}) is hidden there. [Square brackets] = shown only when the words inside have a value; [online: text] = shown only for online services. “Number / value” = show only for: online, in person only, in person offered, price shown, price on request, one package (a single fixed package) or package choice (empty = always); these also work in brackets, e.g. [one package: text].',
    "sp_journey": "One item per step: title + short text. " + 'Words you can use: {service_name}, {kind} (homam / pooja / japam), {Kind} (Homam …), {deity}, {deity_names}, {duration}, {priests}, {price}, {best_days}, {payment_methods}, {payment_note}. An item that uses a word with no value for that service (e.g. {deity}) is hidden there. [Square brackets] = shown only when the words inside have a value; [online: text] = shown only for online services. “Number / value” = show only for: online, in person only, in person offered, price shown, price on request, one package (a single fixed package) or package choice (empty = always); these also work in brackets, e.g. [one package: text].',
    "sp_prepare": "One item per tip: icon, title, short text. " + 'Words you can use: {service_name}, {kind} (homam / pooja / japam), {Kind} (Homam …), {deity}, {deity_names}, {duration}, {priests}, {price}, {best_days}, {payment_methods}, {payment_note}. An item that uses a word with no value for that service (e.g. {deity}) is hidden there. [Square brackets] = shown only when the words inside have a value; [online: text] = shown only for online services. “Number / value” = show only for: online, in person only, in person offered, price shown, price on request, one package (a single fixed package) or package choice (empty = always); these also work in brackets, e.g. [one package: text].',
    "sp_sankalpam": "One item per detail: icon + title. Paragraph text = the note under the list. " + 'Words you can use: {service_name}, {kind} (homam / pooja / japam), {Kind} (Homam …), {deity}, {deity_names}, {duration}, {priests}, {price}, {best_days}, {payment_methods}, {payment_note}. An item that uses a word with no value for that service (e.g. {deity}) is hidden there. [Square brackets] = shown only when the words inside have a value; [online: text] = shown only for online services. “Number / value” = show only for: online, in person only, in person offered, price shown, price on request, one package (a single fixed package) or package choice (empty = always); these also work in brackets, e.g. [one package: text].',
    "sp_gift": "Paragraph text: first paragraph = main text, second = the small note. Button opens WhatsApp. " + 'Words you can use: {service_name}, {kind} (homam / pooja / japam), {Kind} (Homam …), {deity}, {deity_names}, {duration}, {priests}, {price}, {best_days}, {payment_methods}, {payment_note}. An item that uses a word with no value for that service (e.g. {deity}) is hidden there. [Square brackets] = shown only when the words inside have a value; [online: text] = shown only for online services. “Number / value” = show only for: online, in person only, in person offered, price shown, price on request, one package (a single fixed package) or package choice (empty = always); these also work in brackets, e.g. [one package: text].',
    "sp_faq": "One item per question: title = question, short text = answer, Link = column (1 or 2). This service's "
              "own questions (Services → the service → ⑪) are added after these. " + 'Words you can use: {service_name}, {kind} (homam / pooja / japam), {Kind} (Homam …), {deity}, {deity_names}, {duration}, {priests}, {price}, {best_days}, {payment_methods}, {payment_note}. An item that uses a word with no value for that service (e.g. {deity}) is hidden there. [Square brackets] = shown only when the words inside have a value; [online: text] = shown only for online services. “Number / value” = show only for: online, in person only, in person offered, price shown, price on request, one package (a single fixed package) or package choice (empty = always); these also work in brackets, e.g. [one package: text].',
    "cp_ribbon": 'One item per label in the strip. Link: main = live clock of the main city, ist = clock in Chennai. ' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_glance": 'One item per row: icon, title, short text. ' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_time": 'Items = the 4 column titles of the table. Paragraph = the note under it. ' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_online": 'One item per step: icon, title, short text. ' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_sankalpam": 'One item per detail: icon + title. Paragraph = the note under it. ' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_payment": 'The methods come from Website Settings. ' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_prasadam": 'Heading = box when Prasadam is couriered; sub heading = box when it is not. Items = the rows (title + text). ' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_popular": '' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_cities": '' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_faq": 'One item per question: title = question, short text = answer. ' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_others": '' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_city_note": 'Items: title = box heading, short text = its text (blank line = new paragraph). Link: tz = time note (the time is shown in bold after the title, then the short text), note = small note. ' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "cp_city_others": '' + 'Words you can use: {country}, {the_country} (the USA), {city}, {main_city}, {first_city}, {diff_phrase}, {local_start}, {payment_methods_short}, {payment_note}, {courier_items}, {prasadam_items}, {prasadam_countries}, {prasadam_cost}, {prasadam_days_india}, {prasadam_days_abroad}, {glance_days}, {faq_days}, {prasadam_abroad_text}, {email}, {city_diff_phrase}, {city_local_start}. An item using a word with no value is hidden; [square brackets] are shown only when their words have a value. “Number / value” = show only when: in person, online only, ships prasadam, no prasadam shipping, international cards, delivery days (several: separate with commas). Prices, payment methods and Prasadam details themselves: admin → Website Settings.',
    "faq": 'One item per question: Title = the question, Short text = the answer. Position sets the order; untick Visible to hide one.',
    "ev_steps": 'One item per step, in order: Title = step name (e.g. Choose Your Event), Short text = the line under it, Icon = the picture in the red box. The “Step 1, 2…” word is the “Word before the step number” box above.',
    "ev_receive": 'One item per box around the red circle (4 boxes): Title = box heading (e.g. Booking Confirmation), Short text = the line under it, Icon = the small round icon. The words inside the red circle are the boxes above.',
    "ev_time": 'One item per clock: Title = city name, Short text = small line under the clock, Number / value = the time zone (e.g. America/New_York – keep the same spelling).',
    "ev_notify": "The form's words. One item per word: Title = the words shown, Number / value = which one (name, contact, country, country_label, other, thanks, error – keep as it is).",
    "svc_needs": 'One arch tile per need: Title, Short text, Icon, Button text and Link (where the tile goes).',
    "svc_included": 'One item per “included” point: Title, Short text, Icon.',
    "svc_steps": 'One item per booking step, in order: Title, Short text, Icon.',
    "svc_spotlight": 'One item per month chip (Jan, Feb …): Title = the words in the chip.',
    "loc_finder": 'One item per quick city button under the search box: Title = the city name.',
    "loc_network": 'One item per counter: Title = the label, Icon, Number / value = the figure. {regions}, {locations}, {services} count automatically; {ist} shows the India clock.',
    "loc_services": 'One card per service type: Title, Short text, Icon or Picture, Button text and Link.',
    "loc_timezones": 'One row per place in the time table: Title = places, Short text = the middle column, Number / value = the difference (e.g. 9½ hours behind).',
    "loc_steps": 'One item per step, in order: Title, Short text, Icon.',
    "mn_basics": 'One item per card: Title, Short text, Icon.',
    "mn_days": 'One item per weekday: Title = the day (Monday …, spelled in full), Short text = the deity / mantra for that day, Link = optional page. Days without an item are not shown.',
    "mn_steps": 'One item per step, in order: Title, Short text, Icon.',
    "mn_ritual": 'One item per card: Title, Short text, Icon, Button text and Link.',
    "mn_learn": 'One item per point: Title, Short text, Icon.',
    "gal_moments": 'One item per counter: Title = the label, Number / value = the figure, Icon. A counter with no figure is hidden.',
    "gal_albums": 'One card per album: Title, Short text, Picture + Picture description, Number / value = the small chip (e.g. Album), Button text and Link (e.g. the service page).',
    "gal_prep": 'One item per photo: Picture, Picture description, Title = caption.',
    "gal_modes": 'One item per box: Title, Short text, Icon.',
    "who_we_are": 'One item per tick point: Title, Icon.',
    "op_what": 'One arch card per item: Title, Short text, Icon.',
    "op_steps": 'One item per step, in order: Title, Short text, Icon.',
    "op_receive": 'One item per point: Title, Short text, Icon.',
    "op_prepare": 'One item per tip: Title, Short text, Icon.',
    "op_compare": 'One row per comparison: Title = the row name, Short text = first line Online, second line In person (press Enter between them).',
}
# Item boxes each design uses (others are hidden on the section screen; designs not listed show every box).
SECTION_ITEM_FIELDS = {
    "faq": ['title', 'description'],
    "ev_steps": ['title', 'description', 'icon'],
    "ev_receive": ['title', 'description', 'icon'],
    "ev_time": ['title', 'description', 'value'],
    "ev_notify": ['title', 'value'],
    "svc_needs": ['title', 'description', 'icon', 'button_text', 'link'],
    "svc_included": ['title', 'description', 'icon'],
    "svc_steps": ['title', 'description', 'icon'],
    "svc_spotlight": ['title'],
    "loc_finder": ['title'],
    "loc_network": ['title', 'icon', 'value'],
    "loc_services": ['title', 'description', 'icon', 'image', 'image_alt', 'button_text', 'link'],
    "loc_timezones": ['title', 'description', 'value'],
    "loc_steps": ['title', 'description', 'icon'],
    "mn_basics": ['title', 'description', 'icon'],
    "mn_days": ['title', 'description', 'link'],
    "mn_steps": ['title', 'description', 'icon'],
    "mn_ritual": ['title', 'description', 'icon', 'button_text', 'link'],
    "mn_learn": ['title', 'description', 'icon'],
    "gal_moments": ['title', 'icon', 'value'],
    "gal_albums": ['title', 'description', 'image', 'image_alt', 'value', 'button_text', 'link'],
    "gal_prep": ['title', 'image', 'image_alt'],
    "gal_modes": ['title', 'description', 'icon'],
    "who_we_are": ['title', 'icon'],
    "op_what": ['title', 'description', 'icon'],
    "op_steps": ['title', 'description', 'icon'],
    "op_receive": ['title', 'description', 'icon'],
    "op_prepare": ['title', 'description', 'icon'],
    "op_compare": ['title', 'description'],
    "banner_cta": ['title', 'icon'],
    "card_grid": ['title', 'description', 'icon', 'image', 'image_alt', 'button_text', 'link'],
    "checklist_split": ['title', 'description', 'icon'],
    "feature_boxes": ['title', 'description', 'icon'],
    "info_cards": ['title', 'description', 'icon', 'image', 'image_alt'],
    "intro_split": ['title', 'icon'],
    "occasion_banner": ['title', 'icon', 'link'],
    "pricing_split": ['title', 'description', 'icon', 'value'],
    "process_steps": ['title', 'description', 'image', 'image_alt'],
    "stats": ['title', 'icon', 'value'],
    "topic_list": ['title', 'icon', 'link'],
    "topic_split": ['title', 'icon', 'link'],
    "type_cards": ['title', 'description', 'image', 'image_alt', 'button_text', 'link'],
    "sp_faq": ['title', 'description', 'icon', 'value', 'link'],
    "sp_journey": ['title', 'description', 'icon', 'value', 'link'],
    "sp_online": ['title', 'description', 'icon', 'value', 'link'],
    "sp_prepare": ['title', 'description', 'icon', 'value', 'link'],
    "sp_sankalpam": ['title', 'description', 'icon', 'value', 'link'],
    "cp_city_note": ['title', 'description', 'icon', 'value', 'link'],
    "cp_faq": ['title', 'description', 'icon', 'value', 'link'],
    "cp_glance": ['title', 'description', 'icon', 'value', 'link'],
    "cp_online": ['title', 'description', 'icon', 'value', 'link'],
    "cp_prasadam": ['title', 'description', 'icon', 'value', 'link'],
    "cp_ribbon": ['title', 'description', 'icon', 'value', 'link'],
    "cp_sankalpam": ['title', 'description', 'icon', 'value', 'link'],
    "cp_time": ['title', 'description', 'icon', 'value', 'link'],
    "sv_card": ['title', 'description', 'value'],
    "sv_filters": ['title', 'description', 'value'],
    "sv_results": ['title', 'description', 'value'],
    "sv_search": ['title', 'description', 'value'],
    "ck_form": ['title', 'description', 'value'],
    "ck_summary": ['title', 'description', 'value'],
}

SECTION_CONTENT_NOTES = {
    "sp_labels": "Every fixed heading, button and table word on the service pages is in “Small words in this section” below. "
                 "{name} = the service name, {kind} = homam / pooja, {deity} = the deity; keep these as they are.",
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
    "ev_featured": 'The event itself (picture, picture description, title, type label, “Online (live video)” line, card text, price, Book Now text) is edited in Upcoming Events – use the “Edit the events” button above. The big card shows the event with the lowest Position. The heading, “Price” label and View Details button are here.',
    "ev_open": "No items. Shows every visible event after the first. “Extra text” = the note shown when no event is open; "
               "the button (e.g. Notify Me → #notify) appears under that note.",
    "ev_notify": 'Items = the words inside the form, one per item: title = the text, Number / value says which one – name, contact, country, country_label (the country list’s name read aloud), other (the “Other country” choice), thanks (message after sending), error (message when something is missing). The form is saved to admin → Contact Enquiries.',
    "mn_library": "No items. The cards are the visible mantras (admin → Mantras); each card uses the mantra's “Line on the Mantra Library card”. "
                  "“Extra text” = an optional note under the cards.",
    "mn_days": "One item per row: title = the day, short text = the deity, link = optional mantra page (e.g. /mantras/shiva-ashtothram-mantra/). "
               "“Extra text” = the note under the table.",
    "ev_steps": 'One item per step, in order: icon, title, short text. The step number is added after the word in “Word before the step number”. Optional button under the path.',
    "ev_receive": 'Four items work best (two each side of the seal): icon, title, short text. The two seal words are here above.',
    "ev_time": "One item per city clock: title = city, short text = its gap with India, Number / value = the time zone (e.g. America/New_York, Europe/London, Asia/Dubai). The middle clock's words are here above.",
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


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title", "banner_thumb", "web_link", "edit_sections", "show_in_menu", "menu_order", "is_active")
    list_display_links = ("title",)
    list_editable = ("show_in_menu", "menu_order", "is_active")
    search_fields = ("title", "slug")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [SectionLinkInline]
    save_on_top = True
    fieldsets = (
        ("Page", {"fields": ("title", "slug", "is_active")}),
        ("Top Banner", {"fields": ("banner_tag", "banner_title", "banner_highlight", "banner_subtitle", ("banner_button_text", "banner_button_link"),
                                   ("banner_button2_text", "banner_button2_link"), ("banner_image", "banner_preview"), "banner_image_alt")}),
        ("Menu", {"fields": ("menu_title", "show_in_menu", "show_in_footer", "menu_order"), "classes": ("collapse",)}),
        ("SEO (Google search)", {"fields": ("meta_title", "meta_description", "meta_keywords"), "classes": ("collapse",)}),
    )
    readonly_fields = ("banner_preview",)

    def get_prepopulated_fields(self, request, obj=None):
        return {} if obj and obj.is_system else self.prepopulated_fields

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

    @admin.display(description="Sections")
    def edit_sections(self, obj):
        return format_html('<a class="button" href="{}">✎ Edit page & {} sections</a>',
                           reverse("admin:core_page_change", args=[obj.pk]), obj.sections.count())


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

    def _word_list(self, obj):
        from .section_words import SECTION_WORDS
        return SECTION_WORDS.get(obj.layout, []) if obj else []

    def get_fieldsets(self, request, obj=None):
        sets = list(super().get_fieldsets(request, obj))
        words = self._word_list(obj)
        if words:
            sets.insert(2, ("Small words in this section", {
                "fields": [f"w__{key}" for key, _l, _t in words],
                "description": "Labels, buttons and notes inside this section. Change the words and save; "
                               "an empty box goes back to the original words."}))
        return sets

    def get_form(self, request, obj=None, **kwargs):
        words = self._word_list(obj)
        if words:
            kwargs["fields"] = None
            kwargs["exclude"] = ("words",)
            fields = {}
            saved = obj.words or {}
            for key, label, text in words:
                long_text = len(text) > 70
                fields[f"w__{key}"] = forms.CharField(   # strip=False keeps spaces some words need (“ and ”)
                    label=label, required=False, strip=False, initial=saved.get(key) or text,
                    widget=forms.Textarea(attrs={"rows": 2, "cols": 80}) if long_text else forms.TextInput(attrs={"size": 70}))
            kwargs["form"] = type("SectionWordsForm", (self.form,), fields)
        form = super().get_form(request, obj, **kwargs)
        for name, label in SECTION_LABELS.get(obj.layout if obj else "", {}).items():
            if name in form.base_fields:
                form.base_fields[name].label = label
                form.base_fields[name].help_text = ""      # the general hint belongs to other designs
        return form

    def save_model(self, request, obj, form, change):
        from .section_words import defaults
        keys = [n[3:] for n in form.cleaned_data if n.startswith("w__")]
        if keys:
            words = dict(obj.words or {})
            base = defaults(obj.layout)
            for key in keys:
                value = form.cleaned_data.get("w__" + key) or ""
                words[key] = value if value.strip() else base.get(key, "")
            obj.words = words
        super().save_model(request, obj, form, change)

    def render_change_form(self, request, context, *args, **kwargs):
        context.update({"section_fields": SECTION_FIELDS, "section_item_hints": SECTION_ITEM_HINTS,
                        "section_content_notes": SECTION_CONTENT_NOTES, "section_item_fields": SECTION_ITEM_FIELDS})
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
        ("Event", {"fields": ("title", "slug", "event_type", "image", "image_alt", "card_text", "description")}),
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
    list_display = ("name", "phone", "country", "email", "pooja_name", "preferred_date", "status", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "country", "created_at")
    search_fields = ("name", "phone", "email", "pooja_name")
    actions = ["export_csv"]
    readonly_fields = ("name", "phone", "country", "email", "pooja_name", "preferred_date", "message", "created_at")

    @admin.action(description="Export selected enquiries to Excel (colour)")
    def export_csv(self, request, queryset):
        from .exports import excel_response, local
        return excel_response("enquiries", ["Received on", "Name", "WhatsApp / phone", "Country", "Email", "Pooja / Homam wanted", "Preferred date",
                                          "Message", "Status", "Your notes"],
                            ([local(e.created_at), e.name, e.phone, e.country, e.email, e.pooja_name,
                              e.preferred_date.strftime("%d-%m-%Y") if e.preferred_date else "", e.message,
                              e.get_status_display(), e.admin_notes] for e in queryset.order_by("-created_at")))
    fieldsets = (
        ("Enquiry from website", {"fields": ("name", "phone", "country", "email", "pooja_name", "preferred_date", "message", "created_at")}),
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


@admin.register(OldAddress)
class OldAddressAdmin(admin.ModelAdmin):
    list_display = ("old_path", "new_url", "is_active")
    list_editable = ("new_url", "is_active")
    list_filter = ("is_active",)
    search_fields = ("old_path", "new_url")
    list_per_page = 100
