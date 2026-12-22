"""International customers: say plainly that they can book for parents, family and ancestors in India,
with the Sankalpam details (Name, Nakshatra, Gothram) – country pages and the Online Pooja FAQ."""
from django.db import migrations

FAMILY_Q = "Can I book a Homam or Pooja for my parents or family in India?"
FAMILY_A = ("Yes. Many families in {the_country} book Homams and Poojas for their parents, relatives in India, "
            "or for their ancestors (Pitru rituals). Give each person's Name, Nakshatra (birth star) and Gothram, "
            "and the purpose of the ritual. The priest recites the Sankalpam in their names, and you and your "
            "family in India can join the same live video from wherever you are.")
OP_OLD = ("Yes. You can enquire about booking a Homam or Pooja for family members at another location. "
          "Share their details with our team so we can guide you through the arrangements.")
OP_NEW = ("Yes. Families living abroad often book Homams and Poojas for their parents and relatives in India, "
          "or for their ancestors (Pitru rituals). Share each person's Name, Nakshatra (birth star) and Gothram "
          "and the purpose of the ritual – the Sankalpam is recited in their names, and everyone can join the "
          "live video from home.")
SANK_OLD = "Send them after booking on WhatsApp[ or by email to {email}], at least a day before the ritual."
SANK_NEW = ("Booking for parents, family members or ancestors in India? Give their details – the Sankalpam is "
            "recited in their names. Send them after booking on WhatsApp[ or by email to {email}], at least a day "
            "before the ritual.")


def forwards(apps, schema_editor):
    Section = apps.get_model("core", "Section")
    SectionItem = apps.get_model("core", "SectionItem")
    for faq in Section.objects.filter(page__slug="country-page", layout="cp_faq"):
        if not faq.items.filter(title=FAMILY_Q).exists():
            for it in faq.items.filter(order__gte=2):
                it.order += 1
                it.save(update_fields=["order"])
            SectionItem.objects.create(section=faq, title=FAMILY_Q, description=FAMILY_A, order=2, is_active=True)
    for s in Section.objects.filter(page__slug="country-page", layout="cp_sankalpam", description=SANK_OLD):
        s.description = SANK_NEW
        s.save()
    for s in Section.objects.filter(page__slug="country-page", layout="cp_prasadam", heading="Prasadam Delivery to {country}"):
        s.heading = "Prasadam & Blessings"
        s.save()
    SectionItem.objects.filter(section__page__slug="online-pooja", description=OP_OLD).update(
        title="Can I book a ritual for my parents or family in India?", description=OP_NEW)


class Migration(migrations.Migration):
    dependencies = [("core", "0077_home_price_box")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
