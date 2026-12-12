"""Brevo (Sendinblue) email over its HTTPS API – used on Render.

Render's servers block outgoing SMTP ports, so on Render emails go through Brevo's web API instead
(https://api.brevo.com/v3/smtp/email). It is switched on only when BREVO_API_KEY is set in the environment
(Render → Environment). Locally that variable is not set, so the SMTP settings from the admin panel are used.

Every Django email (booking confirmations with the invoice PDF, admin alerts, enquiry alerts, test email) is turned
into Brevo's JSON: sender, to, reply-to, subject, HTML + text, attachments. The inline logo (cid:) is replaced by
the logo's public web address, because Brevo's API does not take inline images.
"""
import base64
import logging
import os
from email.utils import getaddresses, parseaddr

import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

log = logging.getLogger(__name__)
API_URL = "https://api.brevo.com/v3/smtp/email"


def _contact(addr):
    name, email = parseaddr(addr)
    return {"email": email, **({"name": name} if name else {})}


def _public_url(path):
    base = (getattr(settings, "SITE_URL", "") or os.getenv("RENDER_EXTERNAL_URL", "")).rstrip("/")
    return f"{base}{path}" if base and path else ""


class BrevoAPIBackend(BaseEmailBackend):
    def __init__(self, api_key=None, fail_silently=False, **kwargs):
        super().__init__(fail_silently=fail_silently)
        # strip spaces, line breaks and quotes that sneak in when the key is pasted into Render
        self.api_key = (api_key or getattr(settings, "BREVO_API_KEY", "")).strip().strip("'\"").strip()

    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages:
            try:
                self._send(message)
                sent += 1
            except Exception:
                log.exception("Brevo email failed: %s", message.subject)
                if not self.fail_silently:
                    raise
        return sent

    def _payload(self, message):
        mime = message.message()
        text, html, attachments, inline = "", "", [], {}
        for part in mime.walk():
            if part.is_multipart():
                continue
            ctype = part.get_content_type()
            disposition = (part.get("Content-Disposition") or "").lower()
            data = part.get_payload(decode=True) or b""
            cid = (part.get("Content-ID") or "").strip("<>")
            if cid and disposition.startswith("inline"):
                inline[cid] = part
            elif ctype == "text/plain" and "attachment" not in disposition and not text:
                text = data.decode(part.get_content_charset() or "utf-8", "replace")
            elif ctype == "text/html" and "attachment" not in disposition and not html:
                html = data.decode(part.get_content_charset() or "utf-8", "replace")
            elif data:
                attachments.append({"name": part.get_filename() or "attachment",
                                    "content": base64.b64encode(data).decode()})
        for cid in inline:
            # the only inline image we send is the site logo
            logo = _public_url("/email-logo.png")   # PNG version of the site logo (see bookings.emails.email_logo_png)
            html = html.replace(f'src="cid:{cid}"', f'src="{logo}"' if logo else 'src=""')
        payload = {
            "sender": _contact(message.from_email),
            "to": [{"email": e, **({"name": n} if n else {})} for n, e in getaddresses(message.to)],
            "subject": message.subject,
        }
        if message.cc:
            payload["cc"] = [_contact(a) for a in message.cc]
        if message.bcc:
            payload["bcc"] = [_contact(a) for a in message.bcc]
        if message.reply_to:
            payload["replyTo"] = _contact(message.reply_to[0])
        if html:
            payload["htmlContent"] = html
        if text or not html:
            payload["textContent"] = text or message.body or " "
        if attachments:
            payload["attachment"] = attachments
        return payload

    def _send(self, message):
        r = requests.post(API_URL, json=self._payload(message), timeout=20,
                          headers={"api-key": self.api_key, "accept": "application/json", "content-type": "application/json"})
        if r.status_code >= 300:
            detail = r.text[:300]
            if r.status_code == 401:  # show which key Render is using (prefix + length only, never the whole key)
                kind = ("API key – correct type" if self.api_key.startswith("xkeysib-") else
                        "SMTP key – wrong type, needs an xkeysib- API key" if self.api_key.startswith("xsmtpsib-") else
                        "not a Brevo key")
                detail += f" [Key in use: {self.api_key[:8]}… {len(self.api_key)} characters, {kind}]"
            raise RuntimeError(f"Brevo API {r.status_code}: {detail}")
        log.info("Brevo email sent: %s → %s (%s)", message.subject, message.to, r.json().get("messageId", ""))
