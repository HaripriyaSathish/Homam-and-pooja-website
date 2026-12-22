"""Booking & enquiry emails, sent through the SMTP settings saved in the admin panel (Website Settings)."""
import io
import logging
import os
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from functools import lru_cache

from PIL import Image
from django.core.mail import EmailMessage, EmailMultiAlternatives, get_connection
from django.template.loader import render_to_string
from django.utils.html import strip_tags

from core.models import SiteSettings
from core.templatetags.site_tags import inr
from core.wording import W

log = logging.getLogger(__name__)


def smtp_connection(site=None):
    """Mail connection built from the admin's SMTP settings. Without a server/login, mails go to the terminal."""
    site = site or SiteSettings.load()
    from django.conf import settings
    # EMAIL_TO_CONSOLE=True in .env: test bookings print their mails in the server terminal instead of sending them
    if getattr(settings, "EMAIL_TO_CONSOLE", False):
        return get_connection("django.core.mail.backends.console.EmailBackend")
    # Render: BREVO_API_KEY set in its Environment → send through Brevo's web API (Render blocks SMTP ports)
    if getattr(settings, "BREVO_API_KEY", ""):
        return get_connection("core.brevo.BrevoAPIBackend")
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


LOGO_CID = "site-logo"


@lru_cache(maxsize=4)
def _logo_png(path, mtime):
    """The logo as PNG bytes (WebP etc. converted), sized for the email header. Cached per file version."""
    with Image.open(path) as img:
        img = img.convert("RGBA")
        img.thumbnail((600, 112))  # 2x the 56px display height, sharp on phones
        out = io.BytesIO()
        img.save(out, "PNG", optimize=True)
        return out.getvalue()


def _logo_part(site):
    """Inline logo image (Content-ID: site-logo), or None if there is no logo or it cannot be read."""
    if not site.logo:
        return None
    try:
        path = site.logo.path
        part = MIMEImage(_logo_png(path, os.path.getmtime(path)), "png")
    except Exception:
        log.exception("Email logo could not be embedded")
        return None
    part.add_header("Content-ID", f"<{LOGO_CID}>")
    part.add_header("X-Attachment-Id", LOGO_CID)  # Gmail matches inline images by this too
    part.add_header("Content-Disposition", "inline", filename="logo.png")
    return part


def _send(subject, template, context, to, reply_to=None, site=None, attachments=None):
    """HTML email with the logo embedded inside the message (shows in every mail app, even when the site runs
    on localhost). Structure: mixed[ alternative[ text, related[html, logo] ], attachments… ]."""
    site = site or SiteSettings.load()
    logo = _logo_part(site)
    html = render_to_string(template, {**context, "logo_cid": LOGO_CID if logo else ""})

    html_part = MIMEText(html, "html", "utf-8")
    if logo:  # the image sits next to the HTML that uses it, as Gmail expects
        related = MIMEMultipart("related", type="text/html")
        related.attach(html_part)
        related.attach(logo)
        html_part = related
    body = MIMEMultipart("alternative")
    body.attach(MIMEText(strip_tags(html), "plain", "utf-8"))
    body.attach(html_part)

    # Empty body: Django then only wraps the parts attached below in multipart/mixed.
    msg = EmailMessage(subject, "", from_address(site), to, reply_to=reply_to, connection=smtp_connection(site))
    msg.attach(body)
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
        _send(W("emails", "Booking Confirmed – {booking_id} | {site_name}", booking_id=booking.booking_id, site_name=site.site_name),
              "emails/booking_confirmation.html", ctx, [booking.email],
              reply_to=[site.email] if site.email else None, site=site, attachments=invoice)
        ok = True
    except Exception:  # never break the payment flow because of email
        log.exception("Customer booking email failed for %s", booking.booking_id)
    if site.alert_email:
        try:
            _send(W("emails", "New Paid Booking {booking_id} – ₹{total}", booking_id=booking.booking_id, total=inr(booking.total)),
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
        _send(W("emails", "New Website Enquiry – {name}", name=enquiry.name), "emails/enquiry_admin_alert.html",
              {"enquiry": enquiry, "site": site}, [site.alert_email], reply_to=[enquiry.email] if enquiry.email else None, site=site)
    except Exception:
        log.exception("Enquiry email failed")


def email_logo_png(request):
    """/email-logo.png – the site logo as PNG, for emails sent through Brevo's API (they link the logo instead of
    embedding it, and Outlook cannot show WebP)."""
    from django.http import Http404, HttpResponse
    site = SiteSettings.load()
    if not site.logo:
        raise Http404
    path = site.logo.path
    response = HttpResponse(_logo_png(path, os.path.getmtime(path)), content_type="image/png")
    response["Cache-Control"] = "public, max-age=86400"
    return response
