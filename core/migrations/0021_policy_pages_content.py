"""Privacy Policy and Terms & Conditions, taken from the business's current site (shastrigal.net).
Editable in admin → Policy Pages. Only creates a page that does not exist yet."""
import datetime

from django.db import migrations

CONTACT = """## Contact Us
For questions about this page, please contact:

**Homam & Pooja Services (Shastrigal.net)**
Address: Shivalaya No 82 A, Dhenupuri Housing Colony, Anjaneyar Kovil Street, Madambakkam, Chennai 600126, India
Email: sesha.sathya@gmail.com
Phone / WhatsApp: +91 8825758721 / +91 98415 58766
Website: https://www.shastrigal.net"""

PRIVACY = """## About Us
Shastrigal.net (Homam & Pooja Services) provides authentic Vedic Homams, Poojas, Pandit booking services, online rituals and international Prasadam delivery. Our registered office is at Shivalaya No 82 A, Dhenupuri Housing Colony, Anjaneyar Kovil Street, Madambakkam, Chennai 600126, Tamil Nadu, India.

## Information We Collect
To perform Vedic ceremonies and fulfil bookings, we collect:
- **Contact details:** name, phone/WhatsApp number, email and billing address.
- **Sankalpam details:** Gotram, Nakshatram, Rasi, date of birth and family member names for ritual recitation.
- **Shipping details:** postal address for domestic and international Prasadam courier delivery.
- **Technical data:** IP address, browser type and cookies used to improve site speed and security.

## How We Use Your Information
We use your data only for:
- Conducting Vedic Homams and Poojas as per your Sankalpam.
- Coordinating certified Vedic Pandits and Shastrigal for your rituals.
- Sharing live streaming links (Zoom, Google Meet, YouTube Live) for online poojas.
- Shipping sacred Prasadam to your address.
- Providing requested horoscope readings and astrological remedy consultations.

## Data Privacy & Sharing
Your personal and religious details are strictly confidential.
- Sankalpam information is shared only with the priests performing your rituals.
- Delivery information is shared only with trusted courier services (India Post, DHL, FedEx) to deliver Prasadam.
- We never sell, rent or trade your personal information to third parties.
- All payments are handled securely through encrypted payment gateways. We do not store card numbers or UPI PINs.

## Cookies & Embedded Content
Our website uses standard cookies for site navigation, user preferences and security. Pages may include embedded content (such as YouTube videos or Google Maps) and the Google language switcher, which work under their own privacy policies.

## Your Rights
You can contact us at any time to:
- Review the personal information we hold about you.
- Update your contact or Sankalpam details.
- Request deletion of your account or contact records.

""" + CONTACT

TERMS = """## About Our Services
Shastrigal.net (Homam & Pooja Services) provides authentic Vedic rituals, Homams, Poojas, Vedic Pandit booking, astrological remedy consultations and worldwide Prasadam delivery. By using our website or booking any service, you agree to these Terms and Conditions.

## Bookings & Sankalpam
- **Accurate details:** devotees must provide the correct Name, Gotram, Nakshatram, Rasi and family details for Sankalpam. We are not responsible for rituals performed using incorrect information supplied by the client.
- **Auspicious Muhurtham:** all ceremonies are conducted at mutually agreed Vedic Muhurtham timings. Devotees are requested to be available on time.
- **Online poojas:** live-streaming links (Zoom, Google Meet, YouTube Live) are shared in advance. Devotees are responsible for their own internet connection.

## Spiritual & Astrological Disclaimer
- All Homams, Poojas and rituals are performed strictly according to traditional Vedic scriptures (Shastras) and faith-based customs.
- Results and blessings from spiritual ceremonies and astrological remedies are matters of personal faith. We do not give scientific, medical, financial or legal guarantees of specific outcomes.
- Astrological readings and remedy guidance are advisory and do not replace professional medical, legal or financial advice.

## Payments & Pricing
- Fees for Homams, Poojas, puja samagri (materials) and priest dakshina are quoted in Indian Rupees (INR) or the equivalent international currency.
- Bookings are confirmed when the agreed advance or full payment is received through our secure payment channels.
- Additional rituals, extended chanting counts or extra pandits requested on the day of the ceremony are charged extra.

## Cancellation & Refund Policy
- **Rescheduling:** requests must reach us at least 48 hours before the scheduled Muhurtham, subject to priest availability and auspicious dates.
- **Cancellation by the devotee:** cancellations made 48 hours before the event are refunded after deducting costs already incurred for perishable puja samagri (flowers, fruits, specific ritual items) and administrative expenses. Cancellations made within 24 hours of the pooja are non-refundable.
- **Cancellation by Shastrigal:** if an event cannot go ahead because of an unavoidable emergency, we will reschedule with your consent or give a 100% refund.

## Prasadam Shipping & Customs
- We ship consecrated Prasadam (such as Vibhuti, Kumkum, energised Raksha and dry items) across India and to international destinations (USA, UK, Australia and more).
- Delivery times depend on domestic courier and international postal services.
- Because of international customs rules, perishable cooked prasadam cannot be shipped overseas. Any customs duties or clearance taxes in the destination country are paid by the recipient.

## Intellectual Property
All website content, ritual descriptions, mantra guides, photos and logos on https://www.shastrigal.net belong to Homam & Pooja Services and are protected by copyright law.

## Governing Law & Jurisdiction
These Terms and Conditions are governed by the laws of India. Any dispute about our services is subject only to the courts in Chennai, Tamil Nadu, India.

""" + CONTACT

PAGES = [
    dict(slug="privacy-policy", title="Privacy Policy", footer_order=1,
         intro="How Shastrigal collects, uses and protects your personal and Sankalpam details.",
         content=PRIVACY),
    dict(slug="terms-and-conditions", title="Terms and Conditions", footer_order=2,
         intro="Bookings, payments, cancellations and Prasadam shipping for Shastrigal Homam and Pooja services.",
         content=TERMS),
]


def forwards(apps, schema_editor):
    PolicyPage = apps.get_model("core", "PolicyPage")
    for data in PAGES:
        if not PolicyPage.objects.filter(slug=data["slug"]).exists():
            PolicyPage.objects.create(last_updated=datetime.date(2026, 10, 1), **data)


def backwards(apps, schema_editor):
    apps.get_model("core", "PolicyPage").objects.filter(slug__in=[p["slug"] for p in PAGES]).delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0020_policy_pages_language")]
    operations = [migrations.RunPython(forwards, backwards)]
