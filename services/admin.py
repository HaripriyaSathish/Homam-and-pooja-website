from django import forms
from django.contrib import admin
from django.contrib.admin.widgets import FilteredSelectMultiple

from core.admin import thumb

from .models import Service, ServiceCategory, ServiceImage, ServicePackage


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
    list_display = ("name", "image_thumb", "category", "price_display", "online_enabled", "offline_enabled", "is_featured", "order", "is_active")
    list_editable = ("online_enabled", "offline_enabled", "is_featured", "order", "is_active")
    list_filter = ("category", "countries", "online_enabled", "offline_enabled", "is_featured", "is_active")
    actions = ["turn_online_on", "turn_online_off", "turn_offline_on", "turn_offline_off"]
    search_fields = ("name", "short_description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [PackageInline, ServiceImageInline]
    filter_horizontal = ("also_categories",)
    save_on_top = True
    fieldsets = (
        ("Service", {"fields": ("name", "slug", "sku", "category", "also_categories", "image", "short_description")}),
        ("Price", {"fields": (("price", "max_price"), "price_on_call", "price_note"),
                   "description": "Add price packages at the bottom of this page if the customer should choose an option."}),
        ("Details", {"fields": ("description", "benefits", "includes", "package_label", "duration", "location_label")}),
        ("Service mode", {"fields": (("online_enabled", "offline_enabled"),),
                          "description": "Switch Online and / or Offline on for this service. Keep at least one on."}),
        ("Display", {"fields": (("is_featured", "is_active", "order"), "show_on_services")}),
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

    @admin.display(description="Price")
    def price_display(self, obj):
        if obj.has_range:
            return f"₹{obj.min_price:,.0f} – ₹{obj.top_price:,.0f}"
        return f"₹{obj.min_price:,.0f}"
