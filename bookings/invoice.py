"""Invoice PDF for a paid booking – A4, in the website's colours (deep red, gold, cream) and fonts (Playfair / Poppins).

build_invoice_pdf(booking) -> bytes. Business details come from admin → Website Settings
(name, address, phone, email, optional GSTIN / PAN, invoice note); the invoice number is given once at payment.
"""
import io
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.utils import timezone
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from core.models import SiteSettings

# website theme
RED = (155 / 255, 14 / 255, 7 / 255)        # #9B0E07
DARK = (110 / 255, 9 / 255, 4 / 255)        # #6E0904
GOLD = (235 / 255, 194 / 255, 122 / 255)    # #EBC27A
CREAM = (1, 247 / 255, 234 / 255)           # #FFF7EA
SOFT = (253 / 255, 235 / 255, 208 / 255)    # #FDEBD0
INK = (59 / 255, 37 / 255, 32 / 255)        # #3B2520
MUTED = (125 / 255, 98 / 255, 86 / 255)
GREEN = (30 / 255, 126 / 255, 52 / 255)

FONT_DIR = Path(settings.BASE_DIR) / "static" / "fonts"
_fonts_ready = False


def _fonts():
    global _fonts_ready
    if _fonts_ready:
        return
    for name, file in [("Head", "PlayfairDisplay-Bold.ttf"), ("Body", "Poppins-Regular.ttf"),
                       ("Body-Med", "Poppins-Medium.ttf"), ("Body-Semi", "Poppins-SemiBold.ttf"),
                       ("Body-Bold", "Poppins-Bold.ttf")]:
        pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / file)))
    _fonts_ready = True


def inr(value):
    """₹ in Indian grouping: 1,23,456.00"""
    value = Decimal(value or 0).quantize(Decimal("0.01"))
    whole, frac = f"{value:.2f}".split(".")
    neg = whole.startswith("-")
    whole = whole.lstrip("-")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        whole = ",".join(parts + [tail])
    return f"{'-' if neg else ''}₹{whole}.{frac}"


_ONES = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve",
         "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
_TENS = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]


def _two(n):
    return _ONES[n] if n < 20 else (_TENS[n // 10] + (" " + _ONES[n % 10] if n % 10 else ""))


def _three(n):
    h, r = divmod(n, 100)
    return ((_ONES[h] + " Hundred" + (" " if r else "")) if h else "") + (_two(r) if r else "")


def amount_in_words(value):
    """Indian system: 13500 -> 'Rupees Thirteen Thousand Five Hundred Only'"""
    value = Decimal(value or 0).quantize(Decimal("0.01"))
    rupees, paise = int(value), int((value - int(value)) * 100)
    if rupees == 0:
        words = "Zero"
    else:
        parts, n = [], rupees
        for div, name in [(10 ** 7, "Crore"), (10 ** 5, "Lakh"), (1000, "Thousand")]:
            q, n = divmod(n, div)
            if q:
                parts.append(f"{_three(q) if q < 1000 else amount_in_words(q).replace('Rupees ', '').replace(' Only', '')} {name}")
        if n:
            parts.append(_three(n))
        words = " ".join(parts)
    out = f"Rupees {words}"
    if paise:
        out += f" and {_two(paise)} Paise"
    return out + " Only"


def _logo(site):
    f = site.logo or site.footer_logo
    if not f:
        return None
    try:
        im = Image.open(f.path)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            bg = Image.new("RGB", im.size, (255, 255, 255))
            bg.paste(im, mask=im.split()[-1])
            im = bg
        return ImageReader(im.convert("RGB"))
    except Exception:
        return None


def _text(c, x, y, s, font="Body", size=9, color=INK, align="left"):
    c.setFont(font, size)
    c.setFillColorRGB(*color)
    if align == "right":
        c.drawRightString(x, y, s)
    elif align == "center":
        c.drawCentredString(x, y, s)
    else:
        c.drawString(x, y, s)


def _lines(c, x, y, s, width, font="Body", size=9, color=INK, leading=13):
    """Wrapped text; returns the y below it."""
    for line in simpleSplit(s or "", font, size, width):
        _text(c, x, y, line, font, size, color)
        y -= leading
    return y


def build_invoice_pdf(booking):
    _fonts()
    site = SiteSettings.load()
    booking.assign_invoice_number()
    items = list(booking.items.all())

    buf = io.BytesIO()
    W, H = A4
    M = 36  # page margin
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle(f"Invoice {booking.invoice_number}")
    c.setAuthor(site.invoice_business_name or site.site_name)

    # ---------- header band ----------
    band = 118
    c.setFillColorRGB(*RED)
    c.rect(0, H - band, W, band, stroke=0, fill=1)
    c.setFillColorRGB(*DARK)
    c.rect(0, H - band, W, 6, stroke=0, fill=1)
    c.setFillColorRGB(*GOLD)
    c.rect(0, H - band - 3, W, 3, stroke=0, fill=1)

    x = M
    logo = _logo(site)
    if logo:
        iw, ih = logo.getSize()
        lh = 62
        lw = min(170, iw * lh / ih)
        c.setFillColorRGB(1, 1, 1)
        c.roundRect(x, H - 30 - lh - 8, lw + 16, lh + 16, 10, stroke=0, fill=1)
        c.drawImage(logo, x + 8, H - 30 - lh, lw, lh, mask="auto", preserveAspectRatio=True)
        x += lw + 32
    business = site.invoice_business_name or site.site_name
    if not logo:  # the logo already carries the name
        _text(c, x, H - 52, business, "Head", 18, (1, 1, 1))
        if site.tagline:
            _text(c, x, H - 70, site.tagline, "Body", 9, (1, 0.9, 0.85))
    elif site.tagline:
        _text(c, x, H - 56, site.tagline, "Head", 13, (1, 0.93, 0.88))

    _text(c, W - M, H - 50, "INVOICE", "Head", 26, (1, 1, 1), "right")
    _text(c, W - M, H - 70, booking.invoice_number, "Body-Semi", 10, GOLD, "right")
    _text(c, W - M, H - 85, f"Date: {booking.invoice_date:%d %b %Y}", "Body", 9, (1, 0.92, 0.88), "right")

    # ---------- from / bill to ----------
    y = H - band - 34
    colw = (W - 2 * M - 20) / 2

    def block(x0, title, rows):
        _text(c, x0, y, title, "Body-Semi", 8.5, RED)
        c.setStrokeColorRGB(*GOLD)
        c.setLineWidth(1)
        c.line(x0, y - 5, x0 + colw, y - 5)
        yy = y - 20
        for i, (txt, font) in enumerate(rows):
            if txt:
                yy = _lines(c, x0, yy, txt, colw, font, 10.5 if i == 0 else 9, INK if i == 0 else MUTED, 13.5)
        return yy

    address = (site.address or "").replace("\n", ", ").strip()
    if address.lower().startswith(business.lower()):  # the saved address already starts with the shop name
        address = address[len(business):].lstrip(" ,")
    seller = [(business, "Body-Semi"), (address, "Body")]
    contact = " · ".join(p for p in [site.phone_primary, site.email] if p)
    seller.append((contact, "Body"))
    if site.gstin:
        seller.append((f"GSTIN: {site.gstin}", "Body-Med"))
    if site.pan:
        seller.append((f"PAN: {site.pan}", "Body-Med"))
    customer_place = ", ".join(p for p in [booking.address.replace("\n", ", ") if booking.address else "",
                                           booking.city, booking.country] if p)
    buyer = [(booking.full_name, "Body-Semi"), (customer_place, "Body"), (booking.email, "Body"), (booking.phone, "Body")]
    y1 = block(M, "FROM", seller)
    y2 = block(M + colw + 20, "BILL TO", buyer)
    y = min(y1, y2) - 14

    # ---------- booking details strip ----------
    details = [("Booking No.", booking.booking_id), ("Service mode", booking.get_mode_display())]
    if booking.chosen_location:
        details.append(("Location", booking.chosen_location[:40]))
    if booking.preferred_date:
        details.append(("Preferred date", f"{booking.preferred_date:%d %b %Y}"))
    if booking.paid_at and len(details) < 4:   # "Paid on" is also printed next to the PAID stamp
        details.append(("Paid on", f"{timezone.localtime(booking.paid_at):%d %b %Y}"))
    sh = 44
    c.setFillColorRGB(*CREAM)
    c.setStrokeColorRGB(*GOLD)
    c.roundRect(M, y - sh, W - 2 * M, sh, 8, stroke=1, fill=1)
    cw = (W - 2 * M) / len(details)
    for i, (k, v) in enumerate(details):
        cx = M + 14 + i * cw
        _text(c, cx, y - 17, k.upper(), "Body-Semi", 7, MUTED)
        _text(c, cx, y - 32, v, "Body-Semi", 9.5, INK)
    y -= sh + 22

    extra = [("Gotram", booking.gotra), ("Nakshatram", booking.nakshatra), ("Rasi", booking.rashi)]
    extra = [f"{k}: {v}" for k, v in extra if v]
    if extra:
        _text(c, M, y, "   ·   ".join(extra), "Body", 8.5, MUTED)
        y -= 14
    if booking.participant_names:
        y = _lines(c, M, y, "Sankalpam names: " + booking.participant_names.replace("\n", ", "), W - 2 * M, "Body", 8.5, MUTED, 12)
    if extra or booking.participant_names:
        y -= 8

    # ---------- items table ----------
    cols = [("#", 24, "left"), ("Service", 220, "left"), ("Package", 110, "left"), ("Qty", 36, "right"),
            ("Rate", 66, "right"), ("Amount", W - 2 * M - 24 - 220 - 110 - 36 - 66, "right")]
    rh = 24
    c.setFillColorRGB(*RED)
    c.roundRect(M, y - rh, W - 2 * M, rh, 6, stroke=0, fill=1)
    cx = M
    for name, w, al in cols:
        tx = cx + 8 if al == "left" else cx + w - 8
        _text(c, tx, y - 16, name, "Body-Semi", 8.5, (1, 1, 1), al)
        cx += w
    y -= rh
    for n, it in enumerate(items, 1):
        amount = it.price * it.quantity
        svc_lines = simpleSplit(it.service_name, "Body-Med", 9, cols[1][1] - 12) or [""]
        h = max(rh, 10 + 12 * len(svc_lines) + (11 if it.location else 0))
        if n % 2 == 0:
            c.setFillColorRGB(*CREAM)
            c.rect(M, y - h, W - 2 * M, h, stroke=0, fill=1)
        vals = [str(n), None, it.package_name or "—", str(it.quantity), inr(it.price), inr(amount)]
        cx = M
        for (name, w, al), v in zip(cols, vals):
            if v is None:
                ty = y - 16
                for line in svc_lines:
                    _text(c, cx + 8, ty, line, "Body-Med", 9, INK)
                    ty -= 12
                if it.location:
                    _text(c, cx + 8, ty + 1, "Location: " + it.location, "Body", 7.5, RED)
            else:
                tx = cx + 8 if al == "left" else cx + w - 8
                _text(c, tx, y - 16, v, "Body-Semi" if name == "Amount" else "Body", 9, INK, al)
            cx += w
        y -= h
        c.setStrokeColorRGB(*SOFT)
        c.setLineWidth(0.8)
        c.line(M, y, W - M, y)

    # ---------- totals ----------
    y -= 16
    tx_label, tx_val = W - M - 200, W - M - 10
    _text(c, tx_label, y, "Subtotal", "Body", 9.5, MUTED)
    _text(c, tx_val, y, inr(booking.subtotal), "Body-Med", 9.5, INK, "right")
    if booking.additional_charges:
        y -= 17
        _text(c, tx_label, y, "Additional charges", "Body", 9.5, MUTED)
        _text(c, tx_val, y, inr(booking.additional_charges), "Body-Med", 9.5, INK, "right")
    y -= 14
    c.setFillColorRGB(*RED)
    c.roundRect(tx_label - 10, y - 30, W - M - tx_label + 10, 30, 6, stroke=0, fill=1)
    _text(c, tx_label, y - 20, "Total Paid" if booking.payment_status == "paid" else "Total", "Body-Semi", 10.5, (1, 1, 1))
    _text(c, tx_val, y - 20, inr(booking.total), "Body-Bold", 12, (1, 1, 1), "right")

    # paid stamp + amount in words (left of totals)
    wy = y + 8
    _text(c, M, wy, "Amount in words", "Body-Semi", 8, RED)
    _lines(c, M, wy - 14, amount_in_words(booking.total), tx_label - M - 30, "Body-Med", 9, INK, 12)
    y -= 50

    if booking.payment_status == "paid":
        c.saveState()
        c.setStrokeColorRGB(*GREEN)
        c.setFillColorRGB(*GREEN)
        c.setLineWidth(1.6)
        c.roundRect(M, y - 34, 96, 34, 6, stroke=1, fill=0)
        _text(c, M + 48, y - 22, "PAID", "Body-Bold", 15, GREEN, "center")
        c.restoreState()
        pay = ["Paid online via Razorpay"]
        if booking.razorpay_payment_id:
            pay.append(f"Payment ID: {booking.razorpay_payment_id}")
        if booking.paid_at:
            pay.append(f"Paid on: {timezone.localtime(booking.paid_at):%d %b %Y, %I:%M %p}")
        py = y - 9
        for line in pay:
            _text(c, M + 112, py, line, "Body", 8.5, MUTED)
            py -= 12
        y -= 52

    # ---------- note + footer ----------
    if site.invoice_terms:
        y = _lines(c, M, y, site.invoice_terms, W - 2 * M, "Body", 8.5, MUTED, 12) - 4
    _text(c, M, y, "This is a computer-generated invoice and does not need a signature.", "Body", 7.5, MUTED)

    c.setFillColorRGB(*GOLD)
    c.rect(0, 46, W, 2, stroke=0, fill=1)
    c.setFillColorRGB(*DARK)
    c.rect(0, 0, W, 46, stroke=0, fill=1)
    foot = " · ".join(p for p in [business, site.phone_primary, site.email] if p)
    _text(c, W / 2, 26, foot, "Body", 8.5, (1, 0.9, 0.86), "center")
    _text(c, W / 2, 13, "May the divine blessings be with you and your family.", "Body", 7.5, GOLD, "center")

    c.showPage()
    c.save()
    return buf.getvalue()


def invoice_filename(booking):
    return f"Invoice-{booking.invoice_number or booking.booking_id}.pdf"
