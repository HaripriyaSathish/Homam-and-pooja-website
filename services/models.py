from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from core.models import ICON_CHOICES


MIN_PRICE = Decimal("11000")
min_price_rule = MinValueValidator(MIN_PRICE, "Prices start at ₹11,000 – please enter ₹11,000 or more.")


class ServiceCategory(models.Model):
    name = models.CharField("Category name", max_length=100)
    slug = models.SlugField("Web address name", max_length=120, unique=True, blank=True)
    icon = models.CharField("Icon", max_length=60, choices=ICON_CHOICES, blank=True, default="local_fire_department")
    image = models.ImageField("Category image", upload_to="categories/", blank=True)
    description = models.TextField("Short description", blank=True)
    show_in_menu = models.BooleanField("Show in Locations / Services menu", default=True)
    order = models.PositiveIntegerField("Position", default=0)
    menu_order = models.PositiveIntegerField("Position in Locations menu", default=0,
                                             help_text="Order in Locations → Select Services (two per row).")
    is_active = models.BooleanField("Visible", default=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Service Category"
        verbose_name_plural = "Service Categories (Homam, Poojas, Japam…)"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:120]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("services:list") + f"?category={self.slug}"


class Service(models.Model):
    MODE_CHOICES = [("both", "Online & Offline"), ("online", "Online only"), ("offline", "Offline (in person) only")]

    name = models.CharField("Service name", max_length=200)
    slug = models.SlugField("Web address name", max_length=210, unique=True, blank=True)
    category = models.ForeignKey(ServiceCategory, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name="services", verbose_name="Category")
    image = models.ImageField("Main image", upload_to="services/")
    card_crop = models.CharField("Card photo window (automatic)", max_length=60, blank=True,
                                 help_text="Filled automatically when the main image is uploaded, so the deity / ritual sits in the "
                                           "centre of the service card. Clear it and save to work it out again.")
    short_description = models.CharField("Short description (on cards & cart)", max_length=300, blank=True)
    description = models.TextField("Full description", blank=True, help_text="Press Enter twice for a new paragraph.")
    benefits = models.TextField("Key benefits", blank=True,
                                help_text="One benefit per line. Optional icon first, e.g. “spa | Remove Obstacles” "
                                          "(icon names from fonts.google.com/icons).")
    includes = models.TextField("What is included", blank=True,
                                help_text="One item per line. Empty = the standard list (Sankalpam, Pooja Samagri, Pandit Dakshina…).")
    ritual_details = models.TextField("Ritual details (steps)", blank=True,
                                      help_text="One step per line, in order. Empty = the standard steps for a Homam / Japam / Pooja.")

    price = models.DecimalField("Starting price (₹)", max_digits=10, decimal_places=2,
                                validators=[min_price_rule], help_text="Minimum ₹11,000. Used when no packages are added below.")
    max_price = models.DecimalField("Highest price (₹) – optional", max_digits=10, decimal_places=2, null=True, blank=True,
                                    validators=[min_price_rule],
                                    help_text="Shows a price range like ₹11,000 – ₹15,500. Filled automatically from packages.")
    # Admin switches: tick Online, Offline or both. "mode" below is filled in from them automatically.
    online_enabled = models.BooleanField("Online (live video)", default=True,
                                         help_text="Customers can book this service online and watch the live video.")
    offline_enabled = models.BooleanField("Offline (in person)", default=True,
                                          help_text="Our priests can perform this service at the customer's place / temple.")
    mode = models.CharField("Online / Offline", max_length=10, choices=MODE_CHOICES, default="both", editable=False)
    duration = models.CharField("Duration", max_length=80, blank=True, help_text="e.g. 2–3 hours")
    location_label = models.CharField("Location label", max_length=120, blank=True, default="Chennai, Tamil Nadu")
    sku = models.CharField("SKU / code", max_length=40, blank=True, help_text="Shown on the service page. Leave blank to create one automatically.")
    price_on_call = models.BooleanField("On-Call Cost (no fixed price)", default=False,
                                        help_text="Tick to show “On-Call Cost – Contact for Pricing” instead of a price. "
                                                  "Customers call / WhatsApp / send an enquiry instead of adding it to the cart.")
    price_confirmed = models.BooleanField(
        "Price confirmed – show it on the website", default=False,
        help_text="Only confirmed prices are published. Unticked = the price and packages stay saved here, but the website "
                  "shows “Contact for Pricing” with Call / WhatsApp buttons and the service cannot be added to the cart.")
    price_note = models.CharField("Note under the price", max_length=300, blank=True,
                                  help_text="e.g. Pooja Samagri & Pandit Dakshina included.")
    package_label = models.CharField("Package dropdown title", max_length=60, blank=True, default="Number Of Pandits",
                                     help_text="Heading above the package dropdown on the service page.")

    also_categories = models.ManyToManyField("ServiceCategory", blank=True, related_name="extra_services",
                                             verbose_name="Also show in",
                                             help_text="Other menu categories where this service should also appear.")
    online_image = models.ImageField("Online Pooja card image", upload_to="services/online/", blank=True,
                                     help_text="Photo for the Online Pooja page card. Leave empty to use the main image.")
    online_order = models.PositiveIntegerField("Position on Online Pooja page", default=100)
    show_on_services = models.BooleanField("Show on Services page", default=True,
                                           help_text="Untick for online-only offers that should appear only on the Online Pooja page.")
    is_featured = models.BooleanField("Featured (home & location pages)", default=False)
    is_active = models.BooleanField("Visible on website", default=True)
    order = models.PositiveIntegerField("Position", default=0)
    meta_title = models.CharField("SEO title", max_length=200, blank=True,
                                  help_text="Leave empty to use “Service name | Website name”.")
    meta_description = models.CharField("SEO description", max_length=300, blank=True)
    meta_keywords = models.CharField("SEO keywords", max_length=500, blank=True,
                                     help_text="Comma separated. Leave empty to use the website's default keywords.")
    created_at = models.DateTimeField("Added on", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Service (Homam / Pooja)"
        verbose_name_plural = "Services (Homam / Pooja / Rituals)"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:200] or "service"
            slug, n = base, 2
            while Service.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        self.mode = self.mode_from_switches()
        if self.image and (not self.card_crop or self._image_changed()):
            self.card_crop = self.work_out_card_crop()
        super().save(*args, **kwargs)

    def _image_changed(self):
        if not self.pk:
            return True
        old = Service.objects.filter(pk=self.pk).values_list("image", flat=True).first()
        return old != self.image.name

    def work_out_card_crop(self):
        from .focus import find_crop
        try:
            self.image.open("rb")
            self.image.seek(0)
            return ",".join(str(v) for v in find_crop(self.image))
        except Exception:
            return ""

    @property
    def card_img_style(self):
        """CSS that shows the chosen 1.8 : 1 window of the photo inside the card frame."""
        try:
            left, top, w, h = (float(v) for v in self.card_crop.split(","))
        except (ValueError, AttributeError):
            return ""
        if w <= 0 or h <= 0:
            return ""
        return (f"width:{100 / w:.2f}%;height:{100 / h:.2f}%;left:{-left / w * 100:.2f}%;top:{-top / h * 100:.2f}%;"
                f"transform-origin:{(left + w / 2) * 100:.1f}% {(top + h / 2) * 100:.1f}%")

    def mode_from_switches(self):
        if self.online_enabled and self.offline_enabled:
            return "both"
        return "online" if self.online_enabled else "offline"

    def clean(self):
        super().clean()
        if not self.online_enabled and not self.offline_enabled:
            from django.core.exceptions import ValidationError
            raise ValidationError("Please keep at least one of Online or Offline switched on "
                                  "(to hide the service completely, untick “Visible” instead).")

    def get_absolute_url(self):
        return reverse("services:detail", args=[self.slug])

    @property
    def price_hidden(self):
        """No price on the website: “On-Call Cost” services, and prices not yet confirmed."""
        return self.price_on_call or not self.price_confirmed

    @property
    def kind(self):
        """homam / japam / pooja – picks the standard ritual steps and the “About This …” label."""
        text = f"{self.name} {self.category.name if self.category else ''}".lower()
        if "japam" in text or "parayanam" in text:
            return "japam"
        if "homam" in text or "havan" in text:
            return "homam"
        return "pooja"

    @property
    def ritual_steps(self):
        from .content import RITUAL_STEPS
        own = [b.strip() for b in self.ritual_details.splitlines() if b.strip()]
        return own or RITUAL_STEPS[self.kind]

    @property
    def inclusion_list(self):
        from .content import STANDARD_INCLUDES
        return self.include_list or STANDARD_INCLUDES

    @property
    def active_packages(self):
        return [p for p in self.packages.all() if p.is_active]

    @property
    def min_price(self):
        prices = [p.price for p in self.active_packages]
        return min(prices) if prices else self.price

    @property
    def top_price(self):
        prices = [p.price for p in self.active_packages]
        if prices:
            return max(prices)
        return self.max_price or self.price

    @property
    def has_range(self):
        return self.top_price and self.top_price > self.min_price

    @property
    def benefit_list(self):
        return [b.strip() for b in self.benefits.splitlines() if b.strip()]

    BENEFIT_ICONS = ["spa", "balance", "savings", "verified_user", "self_improvement", "local_fire_department", "favorite"]

    @property
    def benefit_items(self):
        """[(icon, text)] – a line may start with “icon | ”."""
        out = []
        for i, line in enumerate(self.benefit_list):
            if "|" in line:
                icon, text = (x.strip() for x in line.split("|", 1))
            else:
                icon, text = self.BENEFIT_ICONS[i % len(self.BENEFIT_ICONS)], line
            out.append((icon or "spa", text))
        return out

    @property
    def display_sku(self):
        if self.sku:
            return self.sku
        prefix = (self.category.name.split()[0] if self.category else "Service").capitalize()
        return f"{prefix}-{self.pk}"

    @property
    def include_list(self):
        return [b.strip() for b in self.includes.splitlines() if b.strip()]

    @property
    def paragraphs(self):
        return [p.strip() for p in self.description.split("\n\n") if p.strip()]

    def price_for(self, package=None):
        return package.price if package else (self.min_price or Decimal("0"))


class ServicePackage(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="packages")
    name = models.CharField("Package name", max_length=120, help_text="e.g. Basic, With Annadhanam, Online Live")
    price = models.DecimalField("Price (₹)", max_digits=10, decimal_places=2, validators=[min_price_rule],
                                help_text="Minimum ₹11,000.")
    description = models.CharField("What's in this package", max_length=300, blank=True)
    order = models.PositiveIntegerField("Position", default=0)
    is_active = models.BooleanField("Available", default=True)

    class Meta:
        ordering = ["order", "price"]
        verbose_name = "Price Package"
        verbose_name_plural = "Price Packages (customers choose one)"

    def __str__(self):
        return f"{self.name} – ₹{self.price:,.0f}"


class ServiceImage(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField("Photo", upload_to="services/gallery/")
    order = models.PositiveIntegerField("Position", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Extra photo"
        verbose_name_plural = "Extra photos for this service"
