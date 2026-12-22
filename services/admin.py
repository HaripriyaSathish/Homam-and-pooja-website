from django import forms
from django.contrib import admin
from django.contrib.admin.widgets import FilteredSelectMultiple

from core.admin import thumb

from .models import FestivalOffer, Service, ServiceCategory, ServiceImage, ServicePackage


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "image_thumb", "icon", "service_count", "page_link", "show_in_menu", "order", "menu_order", "is_active")
    list_editable = ("show_in_menu", "order", "menu_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Image")
    def image_thumb(self, obj):
        return thumb(obj.image)

    @admin.display(description="Menu opens")
    def page_link(self, obj):
        """A Website Page with the same web name (e.g. “ceremonies”) gets its own designed page; otherwise the Services list opens filtered."""
        from django.urls import reverse
        from django.utils.html import format_html
        from core.models import Page
        page = Page.objects.filter(slug=obj.slug).first()
        if page:
            return format_html('<a href="{}">Own page: {}</a>', reverse("admin:core_page_change", args=[page.pk]), page.title)
        return format_html('<span title="Create a Website Page with web address name “{}” to give it its own page">Services list (filtered)</span>', obj.slug)

    @admin.display(description="Services")
    def service_count(self, obj):
        return obj.services.count()


class PackageInline(admin.TabularInline):
    model = ServicePackage
    extra = 1
    fields = ("name", "price", "description", "order", "is_active")


class ServiceImageInline(admin.TabularInline):
    model = ServiceImage
    extra = 0
    fields = ("image", "order")


class ServiceAdminForm(forms.ModelForm):
    """Adds a Countries picker to the service page (it edits Country.services from this side)."""
    countries = forms.ModelMultipleChoiceField(
        queryset=None, required=False, label="Show in countries",
        widget=FilteredSelectMultiple("countries", is_stacked=False),
        help_text="Countries that list this service. A country with NO services ticked shows every service, "
                  "so leaving this empty does not hide the service there.",
    )

    class Meta:
        model = Service
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from core.models import Country
        self.fields["countries"].queryset = Country.objects.all()
        if self.instance.pk:
            self.fields["countries"].initial = self.instance.countries.all()


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    form = ServiceAdminForm
    list_display = ("name", "image_thumb", "category", "price_display", "price_confirmed", "price_on_call", "online_enabled",
                    "offline_enabled", "is_featured", "order", "is_active")
    list_editable = ("price_confirmed", "price_on_call", "online_enabled", "offline_enabled", "is_featured", "order", "is_active")
    list_filter = ("price_confirmed", "price_on_call", "category", "countries", "online_enabled", "offline_enabled", "is_featured", "is_active")
    actions = ["export_prices", "confirm_prices", "unconfirm_prices",
               "turn_online_on", "turn_online_off", "turn_offline_on", "turn_offline_off"]
    search_fields = ("name", "short_description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [PackageInline, ServiceImageInline]
    filter_horizontal = ("also_categories", "related_services")
    save_on_top = True
    fieldsets = (
        ("Service", {"fields": ("name", "slug", "sku", "category", "also_categories", "short_description")}),
        ("Images", {"fields": ("image", "card_image", "deity_image", "card_crop"),
                    "description": "Three pictures: the cover (top of the service page), the card (Services list) and the "
                                   "deity picture (God / Goddess section). Card and deity picture are optional – "
                                   "when empty, the cover image is used."}),
        ("Price", {"fields": (("price", "max_price"), "price_confirmed", "price_on_call", "price_note"),
                   "description": "Add price packages (e.g. 1 / 2 / 3 Pandits) at the bottom of this page. "
                                  "The price is shown on the website only when “Price confirmed” is ticked."}),
        ("Details", {"fields": ("description", "benefits", "ritual_details", "samagri", "includes", "package_label", "duration", "location_label")}),
        ("Deity, who it is for & best days", {"fields": ("deity_name", "deity_about", "deity_names", "who_for", "best_days"),
                                              "classes": ("collapse",),
                                              "description": "Leave empty to use the standard texts for this deity (worked out from the service name)."}),
        ("Service mode", {"fields": (("online_enabled", "offline_enabled"),),
                          "description": "Switch Online and / or Offline on for this service. Keep at least one on."}),
        ("Display", {"fields": (("is_featured", "is_active", "order"), "show_on_services")}),
        ("Related services", {"fields": ("related_services",), "classes": ("collapse",),
                              "description": "Pick up to 4. Leave empty to choose automatically."}),
        ("Countries", {"fields": ("countries",)}),
        ("Online Pooja page", {"fields": ("online_image", "online_order"),
                               "description": "Used when “Online / Offline” is Online or Both."}),
        ("SEO (Google search)", {"fields": ("meta_title", "meta_description", "meta_keywords"), "classes": ("collapse",)}),
    )

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        if "countries" in form.cleaned_data:
            form.instance.countries.set(form.cleaned_data["countries"])

    @admin.display(description="Image")
    def image_thumb(self, obj):
        return thumb(obj.image, 45)

    # ---- bulk switches: tick services in the list, choose an action, press Go ----
    def _switch(self, request, queryset, field, value, label):
        done = skipped = 0
        for s in queryset:
            setattr(s, field, value)
            if not s.online_enabled and not s.offline_enabled:
                skipped += 1
                continue
            s.save()
            done += 1
        msg = f"{label} for {done} service(s)."
        if skipped:
            msg += f" {skipped} skipped – a service needs Online or Offline switched on."
        self.message_user(request, msg)

    @admin.action(description="Switch ONLINE on for selected services")
    def turn_online_on(self, request, queryset):
        self._switch(request, queryset, "online_enabled", True, "Online switched on")

    @admin.action(description="Switch ONLINE off for selected services")
    def turn_online_off(self, request, queryset):
        self._switch(request, queryset, "online_enabled", False, "Online switched off")

    @admin.action(description="Switch OFFLINE on for selected services")
    def turn_offline_on(self, request, queryset):
        self._switch(request, queryset, "offline_enabled", True, "Offline switched on")

    @admin.action(description="Switch OFFLINE off for selected services")
    def turn_offline_off(self, request, queryset):
        self._switch(request, queryset, "offline_enabled", False, "Offline switched off")

    @admin.action(description="Export selected services & prices to Excel (colour)")
    def export_prices(self, request, queryset):
        from core.exports import excel_response
        rows = []
        for s in queryset.select_related("category").prefetch_related("packages").order_by("category__order", "order", "name"):
            shown = "On-Call Cost" if s.price_on_call else ("Shown" if s.price_confirmed else "Hidden – Price on Request")
            pkgs = s.active_packages
            for p in pkgs or [None]:
                rows.append([s.category.name if s.category else "", s.name, p.name if p else "(no packages)",
                             p.price if p else s.price, shown, s.price_note,
                             "Yes" if s.online_enabled else "No", "Yes" if s.offline_enabled else "No",
                             "Yes" if s.is_active else "No", request.build_absolute_uri(s.get_absolute_url())])
        return excel_response("services-prices", ["Category", "Service", "Package / Pandits", "Price (₹)", "On website",
                                                "Note under price", "Online", "In person", "Visible", "Link"], rows,
                              title="Services & Prices", totals=False)

    @admin.action(description="Mark selected prices as CONFIRMED (show on website)")
    def confirm_prices(self, request, queryset):
        n = queryset.update(price_confirmed=True)
        self.message_user(request, f"{n} service price(s) are now shown on the website.")

    @admin.action(description="Mark selected prices as NOT confirmed (hide – Price on Request)")
    def unconfirm_prices(self, request, queryset):
        n = queryset.update(price_confirmed=False)
        self.message_user(request, f"{n} service price(s) are now hidden (Price on Request).")

    @admin.display(description="Price")
    def price_display(self, obj):
        if obj.has_range:
            return f"₹{obj.min_price:,.0f} – ₹{obj.top_price:,.0f}"
        return f"₹{obj.min_price:,.0f}"


@admin.register(FestivalOffer)
class FestivalOfferAdmin(admin.ModelAdmin):
    list_display = ("title", "festival", "start_date", "end_date", "show_in_top_bar", "is_active", "live_now")
    list_editable = ("show_in_top_bar", "is_active")
    list_filter = ("is_active", "show_in_top_bar", "festival")
    search_fields = ("title", "festival", "offer_text")
    filter_horizontal = ("services", "categories")
    fieldsets = (
        ("Offer", {"fields": ("title", "festival", "offer_text", "image", "image_alt")}),
        ("Where it shows", {"fields": ("services", "categories", "show_in_top_bar"),
                            "description": "Shown on the chosen service pages (next to the price). Tick the strip box to "
                                           "also show it at the top of every page."}),
        ("Dates", {"fields": (("start_date", "end_date"), "is_active"),
                   "description": "The offer appears and disappears on these dates by itself."}),
        ("Button", {"fields": ("button_text", "button_link")}),
    )

    @admin.display(boolean=True, description="Showing now")
    def live_now(self, obj):
        return obj.is_live

