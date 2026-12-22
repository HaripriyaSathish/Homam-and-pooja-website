import json
import logging

from django.conf import settings
from django.urls import reverse
from django.contrib import messages
from django.db import transaction
from django.http import Http404, HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from core.models import SiteSettings
from core.views import get_page


def site_word(name):
    """A small word from admin → Website Settings → Small words used on every page."""
    from core.models import SiteSettings
    return getattr(SiteSettings.load(), name, "")
from services.models import Service, ServicePackage

from . import payments
from . import phone_codes
from .cart import Cart, chosen_location
from .emails import send_booking_emails
from .forms import CheckoutForm
from .models import Booking, BookingItem

log = logging.getLogger(__name__)


def _totals(cart):
    lines = cart.lines()
    subtotal = cart.subtotal(lines)
    extra = SiteSettings.load().additional_charges if lines else 0
    return lines, subtotal, extra, subtotal + extra


def cart_view(request):
    cart = Cart(request)
    lines, subtotal, extra, total = _totals(cart)
    return render(request, "pages/cart/index.html", {
        "page": get_page("cart", "Cart"), "lines": lines, "subtotal": subtotal,
        "additional": extra, "total": total, "count": len(cart),
    })


@require_POST
def cart_add(request, service_id):
    service = get_object_or_404(Service, pk=service_id, is_active=True)
    if service.price_hidden:   # “On-Call Cost” / unconfirmed prices are booked by phone / enquiry, not through the cart
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"ok": False, "redirect": service.get_absolute_url()}, status=400)
        messages.info(request, f"Please contact us for the cost of {service.name}.")
        return redirect(service.get_absolute_url())
    package = None
    package_id = request.POST.get("package")
    if package_id:
        package = get_object_or_404(ServicePackage, pk=package_id, service=service, is_active=True)
    elif service.active_packages:
        package = service.active_packages[0]
    cart = Cart(request)
    cart.add(service, package, int(request.POST.get("quantity", 1) or 1), location=chosen_location(request))
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "count": len(cart), "message": (site_word("word_added_note") or "{service} added to cart").replace("{service}", service.name)})
    messages.success(request, (site_word("word_added_page") or "{service} added to your cart.").replace("{service}", service.name))
    if request.POST.get("buy_now"):
        return redirect("bookings:checkout")
    return redirect(request.POST.get("next") or "bookings:cart")


@require_POST
def cart_update(request):
    cart = Cart(request)
    for key in list(cart.data.keys()):
        field = f"qty_{key}"
        if field in request.POST:
            try:
                cart.set_quantity(key, int(request.POST[field]))
            except ValueError:
                pass
    messages.success(request, "Cart updated.")
    return redirect("bookings:cart")


@require_POST
def cart_remove(request, key):
    Cart(request).remove(key)
    messages.info(request, "Item removed from cart.")
    return redirect("bookings:cart")


def checkout(request):
    cart = Cart(request)
    lines, subtotal, extra, total = _totals(cart)
    if not lines:
        messages.info(request, "Your cart is empty. Please add a service first.")
        return redirect("services:list")

    # only offer the modes that every service in the cart has switched on in admin
    allowed = {"online", "offline"}
    for l in lines:
        s = l["service"]
        allowed &= {m for m, on in (("online", s.online_enabled), ("offline", s.offline_enabled)) if on}
    # pre-fill country / city with the location the customer chose in the Locations menu
    loc = next((l["location"] for l in lines if l["location"]), None)
    initial = {"country": loc["country"], "city": loc["city"]} if loc else {"country": "India"}
    from core.models import Section, SectionItem
    words = {}
    for sec in Section.objects.filter(page__slug="cart", layout="ck_form", is_active=True).prefetch_related("items")[:1]:
        words = {(i.value or "").strip(): (i.title, i.description) for i in sec.active_items if i.value}
    form = CheckoutForm(request.POST or None, initial=initial, allowed_modes=allowed, words=words)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            booking = form.save(commit=False)
            booking.subtotal, booking.additional_charges, booking.total = subtotal, extra, total
            booking.chosen_location = ", ".join(dict.fromkeys(l["location"]["label"] for l in lines if l["location"]))[:200]
            booking.save()
            BookingItem.objects.bulk_create([
                BookingItem(booking=booking, service=l["service"], service_name=l["service"].name,
                            package_name=l["package"].name if l["package"] else "",
                            location=(l["location"] or {}).get("label", ""),
                            price=l["price"], quantity=l["quantity"])
                for l in lines
            ])
        request.session["last_booking"] = booking.booking_id
        return redirect("bookings:payment", booking_id=booking.booking_id)

    return render(request, "pages/cart/checkout.html", {
        "page": get_page("cart", "Cart"), "form": form, "lines": lines,
        "qty_word": SectionItem.objects.filter(section__page__slug="cart", section__layout="ck_summary", value="qty",
                                               is_active=True).values_list("title", flat=True).first(),
        "subtotal": subtotal, "additional": extra, "total": total, "chosen_location": loc,
        "phone_lookup": phone_codes.js_lookup(), "phone_lengths": phone_codes.LENGTHS,
    })


def _owns(request, booking):
    return request.session.get("last_booking") == booking.booking_id or request.user.is_staff


def mark_paid(booking_id, payment_id, request=None):
    """Mark a booking paid exactly once (browser return, webhook and re-check can all arrive) and send the
    confirmation + invoice. Returns the booking."""
    with transaction.atomic():
        booking = Booking.objects.select_for_update().get(pk=booking_id)
        if booking.payment_status == "paid":
            return booking
        booking.payment_status = "paid"
        booking.status = "confirmed"
        booking.cashfree_payment_id = str(payment_id or "")
        booking.paid_at = timezone.now()
        booking.save()
    booking.confirmation_email_sent = send_booking_emails(booking, request)
    booking.save(update_fields=["confirmation_email_sent", "updated_at"])
    return booking


def sync_with_cashfree(booking, request=None):
    """Ask Cashfree whether this booking's order was paid (e.g. the customer paid and closed the browser).
    Returns True if the booking is (now) paid."""
    if booking.payment_status == "paid":
        return True
    if not (booking.cashfree_order_id and payments.is_configured()):
        return False
    try:
        p = payments.paid_payment_for_order(booking.cashfree_order_id, booking.total)
    except Exception:
        log.exception("Cashfree check failed for %s", booking.booking_id)
        return False
    if p:
        mark_paid(booking.pk, p.get("cf_payment_id", ""), request=request)
        return True
    return False


def _mark_failed(booking):
    if booking.payment_status == "pending":
        booking.payment_status = "failed"
        booking.save(update_fields=["payment_status", "updated_at"])


def payment(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id)
    if not _owns(request, booking):
        return redirect("core:home")
    if booking.payment_status == "paid":
        Cart(request).clear()
        return redirect("bookings:success", booking_id=booking.booking_id)
    if not payments.is_configured():
        messages.error(request, "Online payment is not configured yet. Please contact us to complete your booking.")
        return redirect("core:contact")
    try:
        # keep the same Cashfree order on reload / retry, so a payment made in another tab is never lost
        order = None
        if booking.cashfree_order_id:
            order = payments.fetch_order(booking.cashfree_order_id)
            # already paid (e.g. in another tab): only then ask for the payment details – one call fewer otherwise
            if order.get("order_status") == "PAID" and sync_with_cashfree(booking, request):
                Cart(request).clear()
                return redirect("bookings:success", booking_id=booking.booking_id)
            if not (order.get("order_status") == "ACTIVE" and order.get("payment_session_id")
                    and payments._same_amount(order.get("order_amount"), booking.total)):
                order = None
        if order is None:
            order = payments.create_order(
                booking,
                return_url=request.build_absolute_uri(reverse("bookings:payment_return")),
                notify_url=request.build_absolute_uri(reverse("bookings:payment_webhook")),
            )
            booking.cashfree_order_id = order["order_id"]
        if booking.payment_status == "failed":
            booking.payment_status = "pending"   # customer is trying again
        booking.save(update_fields=["cashfree_order_id", "payment_status", "updated_at"])
    except Exception:
        log.exception("Cashfree order creation failed for %s", booking.booking_id)
        messages.error(request, "We could not reach the payment gateway. Please try again in a moment.")
        return redirect("bookings:checkout")
    site = SiteSettings.load()
    return render(request, "pages/cart/payment.html", {
        "page": get_page("cart", "Cart"), "booking": booking, "site": site,
        "payment_session_id": order["payment_session_id"], "cashfree_mode": payments.sdk_mode(),
        "test_mode": payments.is_test_mode(),
    })


def payment_return(request):
    """Cashfree sends the customer back here (GET ?order_id=...) after paying, failing or cancelling.
    The query string proves nothing, so the result is always fetched from Cashfree itself."""
    booking = Booking.objects.filter(cashfree_order_id=request.GET.get("order_id", "")).first() \
        if request.GET.get("order_id") else None
    if not booking:
        return redirect("core:home")
    if sync_with_cashfree(booking, request):
        Cart(request).clear()
        request.session["last_booking"] = booking.booking_id
        return redirect("bookings:success", booking_id=booking.booking_id)
    try:
        if payments.has_failed_attempt(booking.cashfree_order_id):
            _mark_failed(booking)
    except Exception:
        log.exception("Cashfree status check failed for %s", booking.booking_id)
    return redirect("bookings:failed", booking_id=booking.booking_id)


@csrf_exempt
@require_POST
def payment_webhook(request):
    """Cashfree → this site, server to server. Confirms the booking even if the customer's browser never came back.
    Each order already carries this address (notify_url) on an https site; it can also be added in
    Cashfree Dashboard → Developers → Webhooks → https://<your site>/payment/webhook/ (signed with the secret key)."""
    if not payments.verify_webhook(request.body, request.headers.get("x-webhook-timestamp", ""),
                                   request.headers.get("x-webhook-signature", "")):
        return HttpResponseBadRequest("bad signature")
    try:
        data = json.loads(request.body)
    except ValueError:
        return HttpResponseBadRequest("bad body")
    event = data.get("type", "")
    body = data.get("data") or {}
    refund = body.get("refund") or {}
    order_id = (body.get("order") or {}).get("order_id", "") or refund.get("order_id", "")
    pay = body.get("payment") or {}
    booking = Booking.objects.filter(cashfree_order_id=order_id).first() if order_id else None
    if not booking:
        bid = ((body.get("order") or {}).get("order_tags") or {}).get("booking_id")
        booking = Booking.objects.filter(booking_id=bid).first() if bid else None
    if not booking:
        log.warning("Cashfree webhook %s for unknown order %s", event, order_id)
        return JsonResponse({"ok": True})   # 200, so Cashfree does not keep retrying
    if event == "PAYMENT_SUCCESS_WEBHOOK" and pay.get("payment_status") == "SUCCESS":
        if not payments._same_amount(pay.get("payment_amount"), booking.total):
            log.error("Webhook amount mismatch for %s", booking.booking_id)
            return JsonResponse({"ok": True})
        mark_paid(booking.pk, pay.get("cf_payment_id", ""))
    elif event in ("PAYMENT_FAILED_WEBHOOK", "PAYMENT_USER_DROPPED_WEBHOOK"):
        _mark_failed(booking)
    elif event == "REFUND_STATUS_WEBHOOK" and refund.get("refund_status") == "SUCCESS":
        mark_refunded(booking, refund.get("refund_amount"), refund.get("cf_refund_id") or refund.get("refund_id", ""))
    return JsonResponse({"ok": True})


def mark_refunded(booking, amount=None, refund_id=""):
    """A refund made in the Cashfree dashboard (or recorded by staff): payment Refunded, booking Cancelled,
    and a line in “Your notes” with the amount and date."""
    if booking.payment_status != "paid":
        return False
    booking.payment_status = "refunded"
    booking.status = "cancelled"
    line = f"Refunded {'₹' + str(amount) if amount else ''} on {timezone.localdate():%d-%m-%Y}" \
           f"{' (Cashfree refund ' + str(refund_id) + ')' if refund_id else ''}."
    booking.admin_notes = ((booking.admin_notes or "").rstrip() + "\n" + line).strip()
    booking.save(update_fields=["payment_status", "status", "admin_notes", "updated_at"])
    return True


def success(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id)
    if not _owns(request, booking):
        return redirect("core:home")
    if booking.payment_status == "paid":
        Cart(request).clear()
    return render(request, "pages/cart/success.html", {"page": get_page("cart", "Cart"), "booking": booking})


def failed(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id)
    if not _owns(request, booking):
        return redirect("core:home")
    if sync_with_cashfree(booking, request):   # the money did go through after all
        Cart(request).clear()
        return redirect("bookings:success", booking_id=booking.booking_id)
    return render(request, "pages/cart/failed.html", {"page": get_page("cart", "Cart"), "booking": booking})


def invoice_download(request, booking_id):
    """PDF invoice of a paid booking – for the customer who booked it (same browser) or staff in the admin."""
    booking = get_object_or_404(Booking, booking_id=booking_id)
    if not _owns(request, booking):
        return redirect("core:home")
    if booking.payment_status != "paid":
        raise Http404("Invoice is available after payment.")
    from .invoice import build_invoice_pdf, invoice_filename
    pdf = build_invoice_pdf(booking)
    resp = HttpResponse(pdf, content_type="application/pdf")
    disposition = "attachment" if request.GET.get("download") else "inline"
    resp["Content-Disposition"] = f'{disposition}; filename="{invoice_filename(booking)}"'
    return resp
