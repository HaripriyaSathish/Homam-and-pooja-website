"""Client's final review (Dec 2026):
- Prasadam is couriered within India only – policy pages and blog no longer mention international delivery
- Clear cancellation & refund rules (24–48 hours) with refund time
- "Astrology Solutions" becomes "Parihara Homam & Pooja" (page, category, links); old addresses redirect
- Old shastrigal.net addresses open the matching new page (admin → Old website addresses)
- Gallery "50+ Vedic Priests" counter hidden (no unconfirmed team-size claims)"""
import datetime
import json
from pathlib import Path

from django.db import migrations

OLD, NEW = "astrology-solutions", "parihara-homam-pooja"
NAME = "Parihara Homam & Pooja"

REFUND_OLD_START = "## Cancellation & Refund Policy"
REFUND_NEW = """## Cancellation & Refund Policy
- **How to cancel or reschedule:** email shastrigal.poojaservice@gmail.com or WhatsApp +91 8825758721 with your Order ID (for example HP-2026-0001). The time we receive your message is used for the rules below.
- **More than 48 hours before the scheduled Muhurtham:** you can reschedule free of charge (subject to priest availability and auspicious dates), or cancel and receive a refund of the amount paid, less any cost already incurred for perishable puja samagri (flowers, fruits and specific ritual items). We tell you the amount deducted before the refund is made.
- **Between 24 and 48 hours before:** a refund is not possible, because the samagri has been bought and the priests assigned. You can reschedule once to another date at no extra charge.
- **Less than 24 hours before, or after the ritual has been performed (including online poojas):** the booking is non-refundable.
- **Cancellation by Shastrigal:** if a ritual cannot go ahead because of an unavoidable emergency, we reschedule it with your consent or give a 100% refund.
- **Duplicate or failed payments:** if you are charged twice for the same booking, or money is deducted for a payment that failed, the extra amount is refunded in full.
- **Refund time:** approved refunds are sent to the original payment method (UPI, card or net banking) within 5–7 working days. Your bank may take a few more days to show the amount.

"""
PRASADAM_NEW = """## Prasadam Delivery
- Prasadam (such as Vibhuti, Kumkum, Raksha and other dry items) is couriered only to addresses within India, usually within 3–7 days of the ritual.
- We do not courier Prasadam outside India. Devotees living abroad receive the blessings of the ritual performed in their family's names, and can ask us to send the Prasadam to family members in India.
- Cooked or perishable prasadam is not couriered.

"""

TEXT_FIXES = {
    "privacy-policy": [
        ("online rituals and international Prasadam delivery.", "online rituals and Prasadam delivery within India."),
        ("trusted courier services (India Post, DHL, FedEx) to deliver Prasadam.", "trusted courier services within India to deliver Prasadam."),
    ],
    "terms-and-conditions": [
        ("astrological parihara (remedy) Homams and Poojas, and worldwide Prasadam delivery.",
         "parihara (remedy) Homams and Poojas, and Prasadam delivery within India."),
        ("Bookings, payments, cancellations and Prasadam shipping", "Bookings, payments, cancellations, refunds and Prasadam delivery"),
    ],
}
POST_FIXES = [
    ("- Prasadam and blessings are provided virtually or by courier in some cases",
     "- Prasadam can be couriered within India; families abroad receive the blessings of the ritual performed in their names"),
    ("Prasad is usually couriered to your registered address after the pooja.",
     "Prasad can be couriered to an address in India after the pooja. Families abroad receive the blessings of the ritual performed in their names."),
    ("They handle everything from puja materials to Sankalpam and deliver Prasadam internationally.",
     "They handle everything from puja materials to Sankalpam, and Prasadam can be sent to family members in India."),
    ("Our astrology and ritual services offer holistic solutions", "Our Vedic Homam and Pooja services offer traditional remedies"),
    ("Our expert astrologers and priests specialize in a range of practices, including horoscope remedies, black magic removal, Hindu rituals, Vedic japam, powerful mantra chanting, homam, and pooja services",
     "Our experienced Vedic priests perform parihara (remedy) Homams, Hindu rituals, Vedic japam, mantra chanting, Homam and Pooja services"),
    ("Our astrologers analyze your horoscope to identify specific planetary alignments that may be causing challenges",
     "If your astrologer has suggested a remedy for a dosha or planetary period, share it with us and our priests will perform the right Homam or Pooja"),
]


def forwards(apps, schema_editor):
    Page = apps.get_model("core", "Page")
    Section = apps.get_model("core", "Section")
    SectionItem = apps.get_model("core", "SectionItem")
    PolicyPage = apps.get_model("core", "PolicyPage")
    OldAddress = apps.get_model("core", "OldAddress")
    ServiceCategory = apps.get_model("services", "ServiceCategory")
    Post = apps.get_model("blog", "Post")

    # 1. Astrology Solutions → Parihara Homam & Pooja
    page = Page.objects.filter(slug=OLD).first()
    if page:
        page.title = page.menu_title = NAME
        page.slug = NEW
        page.meta_title = "Parihara Homam & Pooja – Vedic Remedies Online | Shastrigal"
        page.meta_keywords = "parihara homam, parihara pooja, " + (page.meta_keywords or "").replace("astrology solutions", "parihara homam and pooja").replace("astrology remedies, ", "")
        page.save()
        for s in Section.objects.filter(page=page):
            if s.heading == "Astrology Solutions":
                s.heading = NAME
            s.admin_label = (s.admin_label or "").replace("Astrology –", "Parihara –")
            s.save()
    ServiceCategory.objects.filter(slug=OLD).update(name=NAME, slug=NEW)
    for s in Section.objects.all():
        changed = False
        for f in ("button_link", "button2_link", "description", "button2_text", "button_text"):
            v = getattr(s, f) or ""
            n = v.replace(OLD, NEW).replace("See Astrology Solutions", "See Parihara Homams & Poojas") \
                 .replace(" Our Vedic astrology guidance can help if you need further assistance.",
                          " Our team can help you choose the right Homam or Pooja.")
            if n != v:
                setattr(s, f, n); changed = True
        if changed:
            s.save()
    for i in SectionItem.objects.all():
        if OLD in (i.link or "") or i.title == "Astrology Solutions":
            i.link = (i.link or "").replace(OLD, NEW)
            if i.title == "Astrology Solutions":
                i.title = NAME
            i.save()
    for p in Page.objects.all():
        changed = False
        for f in ("banner_button_link", "banner_button2_link"):
            v = getattr(p, f) or ""
            if OLD in v:
                setattr(p, f, v.replace(OLD, NEW)); changed = True
        if changed:
            p.save()

    # 2. Policy pages
    for slug, fixes in TEXT_FIXES.items():
        pol = PolicyPage.objects.filter(slug=slug).first()
        if not pol:
            continue
        for a, b in fixes:
            pol.content = pol.content.replace(a, b)
            pol.intro = (pol.intro or "").replace(a, b)
        if slug == "terms-and-conditions":
            c = pol.content
            s1, s2 = c.find(REFUND_OLD_START), c.find("## Prasadam Shipping & Customs")
            s3 = c.find("## Intellectual Property")
            if 0 <= s1 < s2 < s3:
                pol.content = c[:s1] + REFUND_NEW + PRASADAM_NEW + c[s3:]
        pol.last_updated = datetime.date(2026, 12, 22)
        pol.save()

    # 3. Blog posts
    for post in Post.objects.all():
        c = post.content
        for a, b in POST_FIXES:
            c = c.replace(a, b)
        if c != post.content:
            post.content = c
            post.save(update_fields=["content"])

    # 4. Gallery counter without a confirmed figure
    SectionItem.objects.filter(section__layout="gal_moments", value="50+").update(is_active=False)

    # 5. Old website addresses
    data = json.loads((Path(__file__).resolve().parent.parent / "data" / "old_site_redirects.json").read_text(encoding="utf-8"))
    data[f"/page/{OLD}/"] = f"/page/{NEW}/"
    for old, new in data.items():
        OldAddress.objects.update_or_create(old_path=old, defaults={"new_url": new, "is_active": True})


class Migration(migrations.Migration):
    dependencies = [("core", "0075_old_addresses"), ("services", "0051_price_minimum_one"), ("blog", "0004_blog_banner_and_festivals")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
