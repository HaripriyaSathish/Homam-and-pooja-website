from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from core.models import ICON_CHOICES


MIN_PRICE = Decimal("1")      # ₹1 lets you test a real Cashfree payment; real services keep their own prices
min_price_rule = MinValueValidator(MIN_PRICE, "Please enter a price of ₹1 or more.")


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
    image = models.ImageField("Cover image (service page)", upload_to="services/",
                              help_text="Big picture at the top of the service page. Best size 1360 × 800 px. "
                                        "Also used for the card and the deity picture when those are empty.")
    card_image = models.ImageField("Card image (Services list)", upload_to="services/cards/", blank=True,
                                   help_text="Picture on the service card in the Services list. Best size 820 × 440 px. "
                                             "Empty = the cover image is used.")
    card_crop = models.CharField("Card photo window (automatic)", max_length=60, blank=True,
                                 help_text="Filled automatically when the cover image is uploaded (used only when there is no card image), so the deity / ritual sits in the "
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
    samagri = models.TextField("Pooja materials (samagri)", blank=True,
                               help_text="One item per line. Empty = the standard list for a Homam / Japam / Pooja, "
                                         "plus the usual offering for the deity.")

    price = models.DecimalField("Starting price (₹)", max_digits=10, decimal_places=2,
                                validators=[min_price_rule], help_text="Minimum ₹1. Used when no packages are added below.")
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
    related_services = models.ManyToManyField("self", blank=True, symmetrical=False, related_name="+",
                                              verbose_name="Related services (suggestions)",
                                              help_text="Shown as “Related Homams & Poojas” at the bottom of this service page. "
                                                        "Leave empty to pick them automatically (same deity first, then same category).")
    deity_name = models.CharField("Deity", max_length=120, blank=True,
                                  help_text="e.g. Lord Ganesha – shown as “About Lord Ganesha”. Empty = filled in automatically "
                                            "from the service name (Ganapathi → Lord Ganesha). Ceremonies with no single deity show no deity box.")
    deity_about = models.TextField("About the deity", blank=True,
                                   help_text="A short paragraph about the deity. Empty = the standard text for this deity.")
    deity_names = models.CharField("Other names of the deity", max_length=400, blank=True,
                                   help_text="Comma separated, e.g. Ganapathi, Vinayaka, Pillaiyar. Empty = the standard names.")
    deity_image = models.ImageField("Deity picture (God / Goddess section)", upload_to="services/deity/", blank=True,
                                    help_text="Portrait picture beside “About the deity”. Best size 600 × 750 px. "
                                              "Empty = the cover image is used.")
    deity_names_label = models.CharField("Heading above the other names", max_length=120, blank=True,
                                         help_text="Empty = “Also known as”.")
    extra_faq = models.TextField("This service's own questions", blank=True,
                                 help_text="One per line: question | answer. Shown with the standard questions.")
    who_for = models.TextField("Who is it for?", blank=True,
                               help_text="One line each, e.g. “Families starting a new business”. Empty = the standard list for this deity.")
    best_days = models.TextField("Best days to perform", blank=True,
                                 help_text="One per line as “Label | Day”, e.g. “Weekday | Friday”. Empty = the traditional days for this deity.")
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
    def card_photo(self):
        """The card's own picture, or the cover image when none is uploaded."""
        return self.card_image or self.image

    @property
    def card_img_style(self):
        """CSS that shows the chosen 1.8 : 1 window of the cover photo inside the card frame.
        A separate card image is already the card's shape, so it is shown whole."""
        if self.card_image:
            return ""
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
        name = self.name.lower()
        if "homam" in name or "havan" in name:        # “Chandi Homam – Chandi Japam” is a Homam
            return "homam"
        if "japam" in name or "parayanam" in name:
            return "japam"
        if "pooja" in name or "puja" in name:
            return "pooja"
        text = (self.category.name if self.category else "").lower()
        if "japam" in text:
            return "japam"
        if "homam" in text:
            return "homam"
        return "pooja"

    @property
    def deity_label(self):
        """“Maha Ganapathi Homam” → “Maha Ganapathi”, used inside the standard ritual steps."""
        import re
        name = re.sub(r"\(.*?\)|–.*$", "", self.name)
        name = re.sub(r"\b(homam|japam|mantra|pooja|puja|parayanam)\b", "", name, flags=re.I)
        return " ".join(name.split()) or self.name

    GENERIC_WORDS = {"sri", "maha", "homam", "japam", "pooja", "puja", "mantra", "shanthi", "shanti", "special",
                     "monthly", "the", "and", "of", "in", "chennai", "online", "days", "day", "devi"}

    def deity_words(self):
        import re
        words = re.findall(r"[a-z]+", self.name.lower())
        return {w[:6] for w in words if w not in self.GENERIC_WORDS and len(w) > 2}

    def suggested_services(self, limit=4):
        """Admin's own picks first; otherwise same deity (Ganapathi Homam ↔ Ganapathi Japam), then same category."""
        base = Service.objects.filter(is_active=True).exclude(pk=self.pk).select_related("category")
        picked = list(self.related_services.filter(is_active=True)[:limit])
        if len(picked) >= limit:
            return picked
        mine, cats = self.deity_words(), {self.category_id, *self.also_categories.values_list("pk", flat=True)}
        scored = []
        for s in base.exclude(pk__in=[p.pk for p in picked]).prefetch_related("packages"):
            score = 3 * len(mine & s.deity_words()) + (2 if s.category_id in cats else 0) + (1 if s.kind == self.kind else 0)
            if score:
                scored.append((-score, s.order, s.name, s))
        scored.sort(key=lambda t: t[:3])
        return picked + [t[3] for t in scored[:limit - len(picked)]]

    @property
    def pandit_summary(self):
        return self.pandit_summary_with({})

    def pandit_summary_with(self, words):
        """“1 to 6 Pandits – you choose” from package names such as “2 Pandits”. The words come from
        admin → Service page (every Homam / Pooja) → Labels on every service page."""
        import re
        counts = sorted({int(m.group(1)) for p in self.active_packages for m in [re.match(r"\s*(\d+)\s*pandit", p.name, re.I)] if m})
        if not counts:
            return ""
        if len(counts) == 1:
            text = words.get("priests_one" if counts[0] == 1 else "priests_many") or ("{count} Pandit" if counts[0] == 1 else "{count} Pandits")
            return text.replace("{count}", str(counts[0]))
        text = words.get("priests_range") or "{from} to {to} Pandits – you choose"
        return text.replace("{from}", str(counts[0])).replace("{to}", str(counts[-1]))

    @property
    def display_duration(self):
        from .content import CEREMONY_DURATIONS, STANDARD_DURATION, match
        return self.duration or match(self.name, CEREMONY_DURATIONS) or STANDARD_DURATION[self.kind]

    @property
    def samagri_list(self):
        from .content import DEITY_SAMAGRI, STANDARD_SAMAGRI, TEMPLE_SAMAGRI, match
        own = [b.strip() for b in self.samagri.splitlines() if b.strip()]
        if own:
            return own
        name = self.name.lower()
        if "kumbabhishekam" in name or "prana pradishtai" in name:
            return TEMPLE_SAMAGRI
        extra = match(self.name, DEITY_SAMAGRI)
        return ([extra] if extra else []) + STANDARD_SAMAGRI[self.kind]

    @property
    def deity(self):
        """The deity box: the standard texts in services/deities.py, replaced by anything filled in admin."""
        from .content import match
        from .deities import DEITIES
        base = match(self.name, DEITIES) or {}
        own_names = [n.strip() for n in self.deity_names.split(",") if n.strip()]
        own_days = [tuple(x.strip() for x in line.split("|", 1)) for line in self.best_days.splitlines() if "|" in line]
        own_for = [line.strip() for line in self.who_for.splitlines() if line.strip()]
        title = self.deity_name.strip() or base.get("title", "")
        if not title:
            return None
        return {
            "title": title,
            "about": self.deity_about.strip() or base.get("about", ""),
            "names": own_names or base.get("names", []),
            "names_label": self.deity_names_label.strip() or ("Also known as" if own_names
                                                              else base.get("names_label", "Also known as")),
            "days": own_days or base.get("days", []),
            "for": own_for or base.get("for", []),
            "image": self.deity_image or self.image,
        }

    @property
    def ritual_steps(self):
        from .content import CEREMONY_STEPS, RITUAL_STEPS, match
        own = [b.strip() for b in self.ritual_details.splitlines() if b.strip()]
        if own:
            return own
        steps = match(self.name, CEREMONY_STEPS)
        if steps:
            return steps
        return [step.format(deity=self.deity_label) for step in RITUAL_STEPS[self.kind]]

    @property
    def inclusion_list(self):
        from .content import STANDARD_INCLUDES
        return self.include_list or STANDARD_INCLUDES

    @property
    def active_packages(self):
        return [p for p in self.packages.all() if p.is_active]

    @property
    def one_package(self):
        """One fixed package with nothing to choose, e.g. the 48-day Mandala Pooja (not “2 Pandits”)."""
        return len(self.active_packages) == 1 and not self.pandit_summary

    @property
    def package_rows(self):
        return self.package_rows_with({})

    def package_rows_with(self, words):
        """[(package, best for)] for the Pandit Options & Pricing table. “Best for” = the package's own
        “What's in this package” text, or the standard line for its place: smallest, middle, largest."""
        pkgs, rows = self.active_packages, []
        for i, pk in enumerate(pkgs):
            if pk.description:
                best = pk.description
            elif i == 0:
                best = (words.get("best_first") or "A complete {kind}").replace("{kind}", self.kind)
            elif i == len(pkgs) - 1 and len(pkgs) > 2:
                best = words.get("best_last") or "Important occasions"
            else:
                best = words.get("best_middle") or "Shared chanting and offerings"
            rows.append((pk, best))
        return rows

    @property
    def first_package_name(self):
        """“1 Pandit” / “2 Pandits” – used in “Which number of Pandits should I choose?”."""
        pkgs = self.active_packages
        return pkgs[0].name if pkgs else ""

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
    def faq_extra(self):
        """[(question, answer)] from “This service's own questions”."""
        out = []
        for line in self.extra_faq.splitlines():
            if "|" in line:
                q, a = (x.strip() for x in line.split("|", 1))
                if q and a:
                    out.append((q, a))
        return out

    @property
    def paragraphs(self):
        return [p.strip() for p in self.description.split("\n\n") if p.strip()]

    def price_for(self, package=None):
        return package.price if package else (self.min_price or Decimal("0"))


class ServicePackage(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="packages")
    name = models.CharField("Package name", max_length=120, help_text="e.g. Basic, With Annadhanam, Online Live")
    price = models.DecimalField("Price (₹)", max_digits=10, decimal_places=2, validators=[min_price_rule],
                                help_text="Minimum ₹1.")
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


class FestivalOfferQuerySet(models.QuerySet):
    def live(self):
        """Switched on, and today is between the start and end dates (an empty date means no limit)."""
        from django.db.models import Q
        from django.utils import timezone
        today = timezone.localdate()
        return self.filter(is_active=True).filter(Q(start_date__isnull=True) | Q(start_date__lte=today)).filter(
            Q(end_date__isnull=True) | Q(end_date__gte=today))


class FestivalOffer(models.Model):
    title = models.CharField("Offer heading", max_length=150, help_text="e.g. “Diwali Special – Lakshmi Kubera Homam”")
    festival = models.CharField("Festival / occasion", max_length=100, blank=True, help_text="e.g. Diwali, Navaratri, New Year")
    offer_text = models.TextField("Offer details", help_text="What the devotee gets, e.g. “Free Prasadam courier within India for "
                                                             "bookings made before 30 October.” Keep it true and specific.")
    image = models.ImageField("Picture (optional)", upload_to="offers/", blank=True)
    image_alt = models.CharField("Picture description (alt text)", max_length=250, blank=True)
    services = models.ManyToManyField(Service, blank=True, related_name="festival_offers", verbose_name="Services in this offer",
                                      help_text="The offer is shown on these service pages.")
    categories = models.ManyToManyField(ServiceCategory, blank=True, related_name="festival_offers",
                                        verbose_name="Or whole categories",
                                        help_text="The offer is shown on every service page in these categories.")
    button_text = models.CharField("Button text", max_length=40, blank=True, default="Book Now")
    button_link = models.CharField("Button link", max_length=300, blank=True,
                                   help_text="e.g. /services/lakshmi-kubera-homam/ – empty = the first service in this offer.")
    start_date = models.DateField("Show from", null=True, blank=True, help_text="Empty = from today.")
    end_date = models.DateField("Show until (last day)", null=True, blank=True, help_text="Empty = until you switch it off.")
    show_in_top_bar = models.BooleanField("Show as a strip at the top of every page", default=False,
                                          help_text="Only one strip is shown – the newest live offer with this ticked.")
    is_active = models.BooleanField("Switched on", default=True)
    created_at = models.DateTimeField("Added on", auto_now_add=True)

    objects = FestivalOfferQuerySet.as_manager()

    class Meta:
        ordering = ["-start_date", "-created_at"]
        verbose_name = "Festival Offer"
        verbose_name_plural = "Festival Offers"

    def __str__(self):
        return self.title

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError("“Show until” must be on or after “Show from”.")

    @property
    def link(self):
        if self.button_link:
            return self.button_link
        first = self.services.filter(is_active=True).first()
        return first.get_absolute_url() if first else reverse("services:list")

    @property
    def is_live(self):
        return FestivalOffer.objects.live().filter(pk=self.pk).exists()


def offers_for(service):
    """Live offers for one service page: the service itself or any of its categories."""
    cats = [service.category_id, *service.also_categories.values_list("pk", flat=True)]
    return FestivalOffer.objects.live().filter(models.Q(services=service) | models.Q(categories__in=cats)).distinct()
