"""Client update (December 2026): new public e-mail, SEO for the target countries, Malaysia in the
Locations menu, and the home page / FAQ starting price (₹11,501, Pooja Samagri & Pandit Dakshina included)."""
from django.db import migrations

EMAIL = "shastrigal.poojaservice@gmail.com"
COUNTRIES = "USA, UK, Canada, Australia, Singapore, Malaysia, UAE and India"
META_DESCRIPTION = ("Book Homam, Pooja and Japam with experienced Vedic priests (Shastrigal) – online live or in person – "
                    f"for devotees in the {COUNTRIES}.")
META_KEYWORDS = ("homam, pooja, japam, online homam, online pooja, vedic priests, shastrigal, hindu priest, pandit, "
                 "homam in USA, pooja in USA, hindu priest USA, homam in UK, pandit in UK, pooja in London, "
                 "homam in Canada, pandit in Toronto, homam in Australia, pandit in Sydney, homam in Singapore, "
                 "pandit in Singapore, homam in Malaysia, pandit in Kuala Lumpur, homam in UAE, pandit in Dubai, "
                 "homam in India, homam in Chennai, griha pravesam, chandi homam, navagraha homam, ganapathi homam")
FOOTER_DESCRIPTOR = "Homam & Pooja Services – USA · UK · Canada · Australia · Singapore · Malaysia · UAE · India"
FAQ_OLD = "Homam services at Shastrigal start from ₹11,000."
FAQ_NEW = ("Homam services at Shastrigal start from ₹11,501 (1 Pandit), with Pooja items (Pooja Samagri) and "
           "Pandit Dakshina included.")


def forwards(apps, schema_editor):
    SiteSettings = apps.get_model("core", "SiteSettings")
    Page = apps.get_model("core", "Page")
    Country = apps.get_model("core", "Country")
    Section = apps.get_model("core", "Section")
    SectionItem = apps.get_model("core", "SectionItem")
    Event = apps.get_model("core", "Event")

    site = SiteSettings.objects.filter(pk=1).first()
    if site:
        site.email = EMAIL
        site.meta_description = META_DESCRIPTION
        site.meta_keywords = META_KEYWORDS
        if not site.footer_descriptor:
            site.footer_descriptor = FOOTER_DESCRIPTOR
        site.save()

    home = Page.objects.filter(slug="home").first()
    if home:
        home.meta_keywords = META_KEYWORDS
        if "Malaysia" not in (home.meta_description or ""):
            home.meta_description = META_DESCRIPTION[:300]
        home.save()
    for slug in ("services", "online-pooja", "locations", "contact", "about"):
        Page.objects.filter(slug=slug, meta_keywords="").update(meta_keywords=META_KEYWORDS)

    Country.objects.filter(name="Singapore & Asia").update(name="Singapore & Malaysia", code="SG")

    Section.objects.filter(page__slug="home", layout="pricing_split", extra_text="₹11,000").update(extra_text="₹11,501")
    for item in SectionItem.objects.filter(description__contains=FAQ_OLD):
        item.description = item.description.replace(FAQ_OLD, FAQ_NEW)
        item.save()

    for ev in Event.objects.filter(service__slug="mandala-pooja-48-days-online"):
        if "36,500" not in ev.description:
            ev.description = ev.description.rstrip() + ("\n\n48-day event package: ₹36,500 – daily pooja for 48 days, "
                                                        "Pooja Samagri and Pandit Dakshina included.")
            ev.save()


class Migration(migrations.Migration):
    dependencies = [("core", "0022_topbar_currency"), ("services", "0026_client_prices_dec_2026")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
