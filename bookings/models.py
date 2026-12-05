import secrets

from django.db import models
from django.urls import reverse
from django.utils import timezone


class Booking(models.Model):
    STATUS = [
        ("pending", "Awaiting payment"),
        ("confirmed", "Confirmed (paid)"),
        ("scheduled", "Scheduled with priest"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]
    PAYMENT_STATUS = [("pending", "Pending"), ("paid", "Paid"), ("failed", "Failed"), ("refunded", "Refunded")]
    MODE = [("online", "Online (live video)"), ("offline", "Offline (priest visits / at temple)")]

    booking_id = models.CharField("Booking number", max_length=20, unique=True, editable=False)
    full_name = models.CharField("Name", max_length=120)
    email = models.EmailField("Email")
    phone = models.CharField("Phone", max_length=30)
    country = models.CharField("Country", max_length=80, blank=True)
    city = models.CharField("City", max_length=80, blank=True)
    address = models.TextField("Address", blank=True)
    gotra = models.CharField("Gotram", max_length=80, blank=True)
    nakshatra = models.CharField("Nakshatram (star)", max_length=80, blank=True)
    rashi = models.CharField("Rasi", max_length=80, blank=True)
    participant_names = models.TextField("Names for sankalpam", blank=True)
    preferred_date = models.DateField("Preferred date", null=True, blank=True)
    mode = models.CharField("Online / Offline", max_length=10, choices=MODE, default="online")
    chosen_location = models.CharField("Location chosen on website", max_length=200, blank=True,
                                       help_text="The city / country the customer picked in the Locations menu.")
    notes = models.TextField("Special instructions", blank=True)

    subtotal = models.DecimalField("Subtotal (₹)", max_digits=12, decimal_places=2, default=0)
    additional_charges = models.DecimalField("Additional charges (₹)", max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField("Total (₹)", max_digits=12, decimal_places=2, default=0)

    status = models.CharField("Booking status", max_length=20, choices=STATUS, default="pending")
    payment_status = models.CharField("Payment", max_length=20, choices=PAYMENT_STATUS, default="pending")
    razorpay_order_id = models.CharField("Razorpay order ID", max_length=100, blank=True)
    razorpay_payment_id = models.CharField("Razorpay payment ID", max_length=100, blank=True)
    razorpay_signature = models.CharField("Razorpay signature", max_length=255, blank=True)
    paid_at = models.DateTimeField("Paid on", null=True, blank=True)
    confirmation_email_sent = models.BooleanField("Confirmation email sent", default=False)
    invoice_number = models.CharField("Invoice number", max_length=30, unique=True, null=True, blank=True, editable=False)
    invoice_date = models.DateField("Invoice date", null=True, blank=True, editable=False)
    admin_notes = models.TextField("Your notes (customer never sees this)", blank=True)

    created_at = models.DateTimeField("Booked on", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Booking"
        verbose_name_plural = "Bookings & Payments"

    def __str__(self):
        return f"{self.booking_id} – {self.full_name}"

    def save(self, *args, **kwargs):
        if not self.booking_id:
            stamp = timezone.localtime().strftime("%y%m%d")
            while True:
                candidate = f"HP{stamp}{secrets.randbelow(9000) + 1000}"
                if not Booking.objects.filter(booking_id=candidate).exists():
                    break
            self.booking_id = candidate
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("bookings:success", args=[self.booking_id])

    def assign_invoice_number(self):
        """Give a paid booking its invoice number once, e.g. INV-2026-0001 (numbers run in order within each year)."""
        if self.invoice_number:
            return self.invoice_number
        from core.models import SiteSettings
        prefix = (SiteSettings.load().invoice_prefix or "INV").strip().upper()
        today = timezone.localdate()
        start = f"{prefix}-{today.year}-"
        last = (Booking.objects.filter(invoice_number__startswith=start)
                .order_by("-invoice_number").values_list("invoice_number", flat=True).first())
        n = int(last.rsplit("-", 1)[1]) + 1 if last else 1
        while Booking.objects.filter(invoice_number=f"{start}{n:04d}").exists():
            n += 1
        self.invoice_number, self.invoice_date = f"{start}{n:04d}", today
        self.save(update_fields=["invoice_number", "invoice_date", "updated_at"])
        return self.invoice_number

    @property
    def amount_paise(self):
        return int(round(self.total * 100))


class BookingItem(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="items")
    service = models.ForeignKey("services.Service", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Service")
    service_name = models.CharField("Service", max_length=200)
    package_name = models.CharField("Package", max_length=120, blank=True)
    location = models.CharField("Location", max_length=120, blank=True)
    price = models.DecimalField("Price (₹)", max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField("Qty", default=1)

    class Meta:
        verbose_name = "Booked service"
        verbose_name_plural = "Booked services"

    def __str__(self):
        return self.service_name

    @property
    def line_total(self):
        return self.price * self.quantity
