"""Cashfree Payment Gateway helpers (PG REST API, no SDK needed).

Keys come from .env: CASHFREE_APP_ID / CASHFREE_SECRET_KEY. Test keys (the App ID starts with "TEST") talk to the
sandbox; live keys talk to production. Nothing else changes when going live.
"""
import base64
import hashlib
import hmac
import re
import secrets
from decimal import Decimal

import requests
from django.conf import settings

API_VERSION = "2023-08-01"


class GatewayError(Exception):
    pass


def is_configured():
    return bool(settings.CASHFREE_APP_ID and settings.CASHFREE_SECRET_KEY)


def is_test_mode():
    return settings.CASHFREE_APP_ID.upper().startswith("TEST")


def sdk_mode():
    """The `mode` value for Cashfree's checkout.js."""
    return "sandbox" if is_test_mode() else "production"


def _base_url():
    return "https://sandbox.cashfree.com/pg" if is_test_mode() else "https://api.cashfree.com/pg"


_http = requests.Session()   # one kept-alive connection to Cashfree: saves a TLS handshake on every call


def _call(method, path, **kwargs):
    resp = _http.request(method, _base_url() + path, timeout=20, headers={
        "x-client-id": settings.CASHFREE_APP_ID,
        "x-client-secret": settings.CASHFREE_SECRET_KEY,
        "x-api-version": API_VERSION,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }, **kwargs)
    if resp.status_code >= 400:
        raise GatewayError(f"Cashfree {method} {path} -> {resp.status_code}: {resp.text[:500]}")
    return resp.json()


def _phone(raw):
    """Cashfree wants digits: 10 digits for India, or the full international number with its + code."""
    raw = (raw or "").strip()
    digits = re.sub(r"\D", "", raw)
    if raw.startswith("+"):   # the checkout form always saves "+<country code> <number>"
        if digits.startswith("91") and len(digits) == 12:
            return digits[2:]          # India: Cashfree shows it as +91 <10 digits>
        return f"+{digits}"            # abroad: keep the country code, e.g. +6581234567 stays Singapore
    return digits or "9999999999"


def create_order(booking, return_url, notify_url=""):
    """Create a Cashfree order for this booking. Returns Cashfree's order (order_id, payment_session_id, ...).
    A fresh order id each time (booking id + a short suffix), since Cashfree order ids can never be reused."""
    body = {
        "order_id": f"{booking.booking_id}-{secrets.token_hex(3).upper()}",
        "order_amount": float(booking.total),
        "order_currency": settings.PAYMENT_CURRENCY,
        "customer_details": {
            "customer_id": booking.booking_id,
            "customer_name": booking.full_name[:100],
            "customer_email": booking.email,
            "customer_phone": _phone(booking.phone),
        },
        # Cashfree fills in {order_id} itself when it sends the customer back
        "order_meta": {"return_url": return_url + ("&" if "?" in return_url else "?") + "order_id={order_id}"},
        "order_note": f"Booking {booking.booking_id}",
        "order_tags": {"booking_id": booking.booking_id},
    }
    if notify_url.startswith("https://"):   # Cashfree only calls https webhook addresses
        body["order_meta"]["notify_url"] = notify_url
    return _call("POST", "/orders", json=body)


def fetch_order(order_id):
    return _call("GET", f"/orders/{order_id}")


def order_payments(order_id):
    return _call("GET", f"/orders/{order_id}/payments") or []


def _same_amount(a, b):
    return Decimal(str(a or 0)).quantize(Decimal("0.01")) == Decimal(str(b or 0)).quantize(Decimal("0.01"))


def paid_payment_for_order(order_id, expected_amount):
    """The successful payment for this order, or None. Checks the amount too."""
    for p in order_payments(order_id):
        if p.get("payment_status") == "SUCCESS" and _same_amount(p.get("payment_amount"), expected_amount):
            return p
    return None


def has_failed_attempt(order_id):
    return any(p.get("payment_status") in ("FAILED", "USER_DROPPED", "CANCELLED") for p in order_payments(order_id))


def verify_webhook(raw_body, timestamp, signature):
    """Cashfree signs webhooks with base64(HMAC-SHA256(timestamp + raw body, secret key))."""
    if not (timestamp and signature and settings.CASHFREE_SECRET_KEY):
        return False
    body = raw_body if isinstance(raw_body, bytes) else raw_body.encode("utf-8")
    digest = hmac.new(settings.CASHFREE_SECRET_KEY.encode(), timestamp.encode() + body, hashlib.sha256).digest()
    return hmac.compare_digest(base64.b64encode(digest).decode(), signature)
