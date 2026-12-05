"""Booking & enquiry emails, sent through the SMTP settings saved in the admin panel (Website Settings)."""
import logging

from django.core.mail import EmailMultiAlternatives, get_connection
from django.template.loader import render_to_string
from django.utils.html import strip_tags

from core.models import SiteSettings
from core.templatetags.site_tags import inr

log = logging.getLogger(__name__)


def smtp_connection(site=None):
    """Mail connection built from the admin's SMTP settings. Without a server/login, mails go to the terminal."""
    site = site or SiteSettings.load()
    if not (site.smtp_host and site.smtp_username):
        return get_connection("django.core.mail.backends.console.EmailBackend")
    return get_connection(
        "django.core.mail.backends.smtp.EmailBackend",
        host=site.smtp_host.strip(),
        port=site.smtp_port,
        username=site.smtp_username.strip(),
        password=site.smtp_password,
        use_tls=site.smtp_security == "tls",
        use_ssl=site.smtp_security == "ssl",
        timeout=20,
    )


def from_address(site):
    return site.smtp_from_email.strip() or site.smtp_username.strip() or "no-reply@homampooja.local"


def _send(subject, template, context, to, reply_to=None, site=None, attachments=None):
    site = site or SiteSettings.load()
    html = render_to_string(template, context)
    msg = EmailMultiAlternatives(subject, strip_tags(html), from_address(site), to, reply_to=reply_to,
                                 connection=smtp_connection(site))
    msg.attach_alternative(html, "text/html")
    for name, data, mime in attachments or []:
        msg.attach(name, data, mime)
    msg.send(fail_silently=False)


def _invoice_attachment(booking):
    """[(filename, pdf bytes, mime)] – empty if the PDF could not be made (the email still goes out)."""
    from .invoice import build_invoice_pdf, invoice_filename
    try:
        pdf = build_invoice_pdf(booking)
        return [(invoice_filename(booking), pdf, "application/pdf")]
    except Exception:
        log.exception("Invoice PDF failed for %s", booking.booking_id)
        return []


def send_test_email(to, site=None):
    """Plain test message; raises on failure so the admin can show the error."""
    site = site or SiteSettings.load()
    EmailMultiAlternatives(
        f"Test email – {site.site_name}",
        "Your SMTP settings are working. Booking confirmations and enquiry alerts will be sent from this account.",
        from_address(site), [to], connection=smtp_connection(site),
    ).send(fail_silently=False)


def send_booking_emails(booking, request=None):
    """Customer confirmation + admin alert after a successful payment. Returns True if the customer mail went out."""
    site = SiteSettings.load()
    from django.conf import settings
    base_url = request.build_absolute_uri("/").rstrip("/") if request else getattr(settings, "SITE_URL", "").rstrip("/")
    invoice = _invoice_attachment(booking) if booking.payment_status == "paid" else []
    ctx = {"booking": booking, "items": booking.items.all(), "site": site, "base_url": base_url, "has_invoice": bool(invoice)}
    ok = False
    try:
        _send(f"Booking Confirmed – {booking.booking_id} | {site.site_name}",
              "emails/booking_confirmation.html", ctx, [booking.email],
              reply_to=[site.email] if site.email else None, site=site, attachments=invoice)
        ok = True
    except Exception:  # never break the payment flow because of email
        log.exception("Customer booking email failed for %s", booking.booking_id)
    if site.alert_email:
        try:
            _send(f"New Paid Booking {booking.booking_id} – ₹{inr(booking.total)}",
                  "emails/booking_admin_alert.html", ctx, [site.alert_email], reply_to=[booking.email], site=site,
                  attachments=invoice)
        except Exception:
            log.exception("Admin booking alert failed for %s", booking.booking_id)
    return ok


def send_enquiry_email(enquiry):
    site = SiteSettings.load()
    if not site.alert_email:
        return
    try:
        _send(f"New Website Enquiry – {enquiry.name}", "emails/enquiry_admin_alert.html",
              {"enquiry": enquiry, "site": site}, [site.alert_email], reply_to=[enquiry.email], site=site)
    except Exception:
        log.exception("Enquiry email failed")
