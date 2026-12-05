"""Razorpay helpers. Keys come from .env (test keys now, live keys later)."""
import razorpay
from django.conf import settings


def is_configured():
    return bool(settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_SECRET)


def is_test_mode():
    return settings.RAZORPAY_KEY_ID.startswith("rzp_test_")


def client():
    return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


def create_order(booking):
    order = client().order.create({
        "amount": booking.amount_paise,
        "currency": settings.PAYMENT_CURRENCY,
        "receipt": booking.booking_id,
        "notes": {"booking_id": booking.booking_id, "customer": booking.full_name[:200]},
    })
    return order["id"]


def fetch_order(order_id):
    return client().order.fetch(order_id)


def order_payments(order_id):
    return client().order.payments(order_id).get("items", [])


def capture_if_authorized(payment):
    """Accounts without auto-capture leave payments 'authorized' (refunded after a few days). Capture them."""
    if payment.get("status") == "authorized":
        payment = client().payment.capture(payment["id"], payment["amount"], {"currency": payment.get("currency", "INR")})
    return payment


def paid_payment_for_order(order_id, expected_paise):
    """The captured payment for this order (capturing it if needed), or None. Checks the amount too."""
    for p in order_payments(order_id):
        if p.get("status") in ("captured", "authorized") and int(p.get("amount", 0)) == int(expected_paise):
            p = capture_if_authorized(p)
            if p.get("status") == "captured":
                return p
    return None


def verify_webhook(body, signature):
    secret = getattr(settings, "RAZORPAY_WEBHOOK_SECRET", "")
    if not (secret and signature):
        return False
    try:
        client().utility.verify_webhook_signature(body.decode("utf-8") if isinstance(body, bytes) else body, signature, secret)
        return True
    except razorpay.errors.SignatureVerificationError:
        return False


def verify_signature(order_id, payment_id, signature):
    try:
        client().utility.verify_payment_signature({
            "razorpay_order_id": order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": signature,
        })
        return True
    except razorpay.errors.SignatureVerificationError:
        return False
