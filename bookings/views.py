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
        return JsonResponse({"ok": True, "count": len(cart), "message": f"{service.name} added to cart"})
    messages.success(request, f"{service.name} added to your cart.")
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
    form = CheckoutForm(request.POST or None, initial=initial, allowed_modes=allowed)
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
        "subtotal": subtotal, "additional": extra, "total": total, "chosen_location": loc,
        "phone_lookup": phone_codes.js_lookup(), "phone_lengths": phone_codes.LENGTHS,
    })


def _owns(request, booking):
    return request.session.get("last_booking") == booking.booking_id or request.user.is_staff


def mark_paid(booking_id, payment_id, signature="", request=None):
    """Mark a booking paid exactly once (browser return, webhook and re-check can all arrive) and send the
    confirmation + invoice. Returns the booking."""
    with transaction.atomic():
        booking = Booking.objects.select_for_update().get(pk=booking_id)
        if booking.payment_status == "paid":
            return booking
        booking.payment_status = "paid"
        booking.status = "confirmed"
        booking.razorpay_payment_id = payment_id
        if signature:
            booking.razorpay_signature = signature
        booking.paid_at = timezone.now()
        booking.save()
    booking.confirmation_email_sent = send_booking_emails(booking, request)
    booking.save(update_fields=["confirmation_email_sent", "updated_at"])
    return booking


def sync_with_razorpay(booking, request=None):
    """Ask Razorpay whether this booking's order was paid (e.g. the customer paid and closed the browser).
    Returns True if the booking is (now) paid."""
    if booking.payment_status == "paid":
        return True
    if not (booking.razorpay_order_id and payments.is_configured()):
        return False
    try:
        p = payments.paid_payment_for_order(booking.razorpay_order_id, booking.amount_paise)
    except Exception:
        log.exception("Razorpay check failed for %s", booking.booking_id)
        return False
    if p:
        mark_paid(booking.pk, p["id"], request=request)
        return True
    return False


def payment(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id)
    if not _owns(request, booking):
        return redirect("core:home")
    if booking.payment_status == "paid" or sync_with_razorpay(booking, request):
        Cart(request).clear()
        return redirect("bookings:success", booking_id=booking.booking_id)
    if not payments.is_configured():
        messages.error(request, "Online payment is not configured yet. Please contact us to complete your booking.")
        return redirect("core:contact")
    try:
        # keep the same Razorpay order on reload / retry, so a payment made in another tab is never lost
        reuse = False
        if booking.razorpay_order_id:
            order = payments.fetch_order(booking.razorpay_order_id)
            reuse = order.get("status") in ("created", "attempted") and int(order.get("amount", 0)) == booking.amount_paise
        if not reuse:
            booking.razorpay_order_id = payments.create_order(booking)
        if booking.payment_status == "failed":
            booking.payment_status = "pending"   # customer is trying again
        booking.save(update_fields=["razorpay_order_id", "payment_status", "updated_at"])
    except Exception:
        log.exception("Razorpay order creation failed for %s", booking.booking_id)
        messages.error(request, "We could not reach the payment gateway. Please try again in a moment.")
        return redirect("bookings:checkout")
    site = SiteSettings.load()
    return render(request, "pages/cart/payment.html", {
        "page": get_page("cart", "Cart"), "booking": booking, "site": site,
        "razorpay_key": settings.RAZORPAY_KEY_ID, "currency": settings.PAYMENT_CURRENCY,
        "test_mode": payments.is_test_mode(),
        "callback_url": request.build_absolute_uri(reverse("bookings:payment_verify")),
        "logo_url": request.build_absolute_uri(site.logo.url) if site.logo else "",
    })


def _failed_attempt_order(request):
    """Redirect mode: on a failed attempt Razorpay posts error[...] fields; the order id is inside error[metadata]."""
    try:
        meta = json.loads(request.POST.get("error[metadata]") or "{}")
    except ValueError:
        meta = {}
    return meta.get("order_id", "")


@csrf_exempt   # Razorpay posts here from its own page (redirect mode); the payment signature is the proof
@require_POST
def payment_verify(request):
    order_id = request.POST.get("razorpay_order_id", "")
    payment_id = request.POST.get("razorpay_payment_id", "")
    signature = request.POST.get("razorpay_signature", "")
    if not order_id and request.POST.get("error[code]"):
        booking = Booking.objects.filter(razorpay_order_id=_failed_attempt_order(request)).first()
        if not booking:
            return redirect("core:home")
        log.info("Razorpay payment failed for %s: %s", booking.booking_id, request.POST.get("error[description]", ""))
        if booking.payment_status == "pending":
            booking.payment_status = "failed"
            booking.save(update_fields=["payment_status", "updated_at"])
        return redirect("bookings:failed", booking_id=booking.booking_id)
    booking = Booking.objects.filter(razorpay_order_id=order_id).first()
    if not booking or not (order_id and payment_id and signature):
        return HttpResponseBadRequest("Invalid payment response")

    if not payments.verify_signature(order_id, payment_id, signature):
        log.warning("Bad Razorpay signature for %s", booking.booking_id)
        if booking.payment_status == "pending":
            booking.payment_status = "failed"
            booking.save(update_fields=["payment_status", "updated_at"])
        return redirect("bookings:failed", booking_id=booking.booking_id)

    # make sure the money is really captured (accounts without auto-capture leave it "authorized")
    try:
        payments.capture_if_authorized(payments.client().payment.fetch(payment_id))
    except Exception:
        log.exception("Razorpay capture check failed for %s", booking.booking_id)
    booking = mark_paid(booking.pk, payment_id, signature, request)
    # coming back from Razorpay's page the browser does not send our session cookie on this POST, so don't
    # touch the session here (it would start an empty one); the success page clears the cart
    if settings.SESSION_COOKIE_NAME in request.COOKIES:
        Cart(request).clear()
        request.session["last_booking"] = booking.booking_id
    return redirect("bookings:success", booking_id=booking.booking_id)


@csrf_exempt
@require_POST
def payment_webhook(request):
    """Razorpay → this site, server to server. Confirms the booking even if the customer's browser never came back.
    Razorpay Dashboard → Settings → Webhooks → URL https://<your site>/payment/webhook/ , events: payment.captured,
    order.paid, payment.failed ; secret = RAZORPAY_WEBHOOK_SECRET in .env"""
    if not payments.verify_webhook(request.body, request.headers.get("X-Razorpay-Signature", "")):
        return HttpResponseBadRequest("bad signature")
    try:
        data = json.loads(request.body)
    except ValueError:
        return HttpResponseBadRequest("bad body")
    event = data.get("event", "")
    pay = (data.get("payload", {}).get("payment", {}) or {}).get("entity", {}) or {}
    order_id = pay.get("order_id") or ((data.get("payload", {}).get("order", {}) or {}).get("entity", {}) or {}).get("id", "")
    booking = Booking.objects.filter(razorpay_order_id=order_id).first() if order_id else None
    if not booking:
        bid = (pay.get("notes") or {}).get("booking_id") if isinstance(pay.get("notes"), dict) else None
        booking = Booking.objects.filter(booking_id=bid).first() if bid else None
    if not booking:
        log.warning("Razorpay webhook %s for unknown order %s", event, order_id)
        return JsonResponse({"ok": True})   # 200, so Razorpay does not keep retrying
    if event in ("payment.captured", "order.paid"):
        if int(pay.get("amount", booking.amount_paise)) != booking.amount_paise:
            log.error("Webhook amount mismatch for %s", booking.booking_id)
            return JsonResponse({"ok": True})
        mark_paid(booking.pk, pay.get("id", ""))
    elif event == "payment.authorized":
        sync_with_razorpay(booking)
    elif event == "payment.failed" and booking.payment_status == "pending":
        booking.payment_status = "failed"
        booking.save(update_fields=["payment_status", "updated_at"])
    return JsonResponse({"ok": True})


@require_POST
def payment_failed_report(request):
    booking = Booking.objects.filter(razorpay_order_id=request.POST.get("razorpay_order_id", "")).first()
    if booking and booking.payment_status == "pending":
        booking.payment_status = "failed"
        booking.save(update_fields=["payment_status", "updated_at"])
    return JsonResponse({"ok": True})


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
    if sync_with_razorpay(booking, request):   # the money did go through after all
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
