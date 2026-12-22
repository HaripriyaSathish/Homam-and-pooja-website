from django.contrib import admin, messages
from django.utils.html import format_html

from .emails import send_booking_emails
from .models import Booking, BookingItem


class BookingItemInline(admin.TabularInline):
    model = BookingItem
    extra = 0
    fields = ("service_name", "package_name", "location", "price", "quantity")
    readonly_fields = fields
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("booking_id", "full_name", "phone", "services", "chosen_location", "total_display", "payment_badge", "status",
                    "preferred_date", "invoice_link", "created_at")
    list_editable = ("status",)
    list_filter = ("payment_status", "status", "mode", "created_at")
    search_fields = ("booking_id", "full_name", "email", "phone", "cashfree_payment_id", "chosen_location")
    inlines = [BookingItemInline]
    actions = ["export_csv", "check_with_cashfree", "resend_confirmation", "record_refund"]
    readonly_fields = ("booking_id", "subtotal", "additional_charges", "total", "payment_status",
                       "cashfree_order_id", "cashfree_payment_id", "paid_at",
                       "confirmation_email_sent", "invoice_number", "invoice_date", "invoice_link", "created_at", "updated_at")
    fieldsets = (
        ("Booking", {"fields": ("booking_id", "status", "created_at")}),
        ("Customer", {"fields": ("full_name", "email", "phone", "chosen_location", ("country", "city"), "address")}),
        ("Pooja details", {"fields": (("mode", "preferred_date"), ("gotra", "nakshatra", "rashi"), "participant_names", "notes")}),
        ("Payment (from Cashfree – cannot be edited)", {"fields": (("subtotal", "additional_charges", "total"), "payment_status",
                                                                  "cashfree_order_id", "cashfree_payment_id", "paid_at",
                                                                  "confirmation_email_sent")}),
        ("Invoice", {"fields": (("invoice_number", "invoice_date"), "invoice_link"),
                     "description": "The PDF invoice is emailed to the customer automatically after payment."}),
        ("Your notes", {"fields": ("admin_notes",)}),
    )

    @admin.display(description="Invoice")
    def invoice_link(self, obj):
        if not obj or not obj.pk or obj.payment_status != "paid":
            return "– (after payment)"
        from django.urls import reverse
        url = reverse("bookings:invoice", args=[obj.booking_id])
        return format_html('<a href="{}" target="_blank">📄 {}</a> &nbsp; <a href="{}?download=1">Download</a>',
                           url, obj.invoice_number or "View invoice", url)

    @admin.display(description="Services")
    def services(self, obj):
        return ", ".join(i.service_name for i in obj.items.all())

    @admin.display(description="Total", ordering="total")
    def total_display(self, obj):
        return f"₹{obj.total:,.2f}"

    @admin.display(description="Payment", ordering="payment_status")
    def payment_badge(self, obj):
        colors = {"paid": "#1e7e34", "pending": "#b8860b", "failed": "#b02a37", "refunded": "#555"}
        return format_html('<b style="color:{}">{}</b>', colors.get(obj.payment_status, "#333"), obj.get_payment_status_display())

    @admin.action(description="Export selected bookings to Excel (colour)")
    def export_csv(self, request, queryset):
        from core.exports import excel_response, local
        header = ["Booking number", "Booked on", "Name", "Email", "Phone", "Country", "City", "Address", "Location chosen",
                  "Services (package × qty)", "Online / Offline", "Preferred date", "Gotram", "Nakshatram", "Rasi",
                  "Names for sankalpam", "Special instructions", "Subtotal (₹)", "Additional charges (₹)", "Total (₹)",
                  "Payment", "Paid on", "Cashfree payment ID", "Booking status", "Invoice number", "Your notes"]
        rows = ([b.booking_id, local(b.created_at), b.full_name, b.email, b.phone, b.country, b.city, b.address, b.chosen_location,
                 "; ".join(f"{i.service_name}{' – ' + i.package_name if i.package_name else ''} × {i.quantity}" for i in b.items.all()),
                 b.get_mode_display(), b.preferred_date.strftime("%d-%m-%Y") if b.preferred_date else "",
                 b.gotra, b.nakshatra, b.rashi, b.participant_names, b.notes, b.subtotal, b.additional_charges, b.total,
                 b.get_payment_status_display(), local(b.paid_at), b.cashfree_payment_id, b.get_status_display(),
                 b.invoice_number, b.admin_notes]
                for b in queryset.prefetch_related("items").order_by("-created_at"))
        return excel_response("bookings", header, rows, title="Bookings & Payments")

    @admin.action(description="Check payment with Cashfree (for pending / failed bookings)")
    def check_with_cashfree(self, request, queryset):
        from .views import sync_with_cashfree
        found = checked = 0
        for booking in queryset.exclude(payment_status="paid"):
            checked += 1
            if sync_with_cashfree(booking, request):
                found += 1
        self.message_user(request, f"Checked {checked} booking(s) with Cashfree – {found} found paid and confirmed "
                                   f"(confirmation email + invoice sent).", messages.SUCCESS)

    @admin.action(description="Re-send confirmation email + invoice to selected (paid) bookings")
    def resend_confirmation(self, request, queryset):
        sent = 0
        for booking in queryset.filter(payment_status="paid"):
            if send_booking_emails(booking, request):
                booking.confirmation_email_sent = True
                booking.save(update_fields=["confirmation_email_sent"])
                sent += 1
        self.message_user(request, f"Confirmation email sent for {sent} booking(s).", messages.SUCCESS)

    @admin.action(description="Mark as refunded (after you refund it in the Cashfree dashboard)")
    def record_refund(self, request, queryset):
        from .views import mark_refunded
        done = sum(1 for b in queryset.filter(payment_status="paid") if mark_refunded(b))
        self.message_user(request, f"{done} booking(s) marked Refunded and Cancelled. Cashfree refunds also update "
                                   "bookings by themselves when the refund notification arrives.", messages.SUCCESS)

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("items")
