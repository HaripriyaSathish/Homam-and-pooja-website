"""The boxes shared by every service page – edited in admin → Website Pages → Service page (every Homam / Pooja).

Each box is a Section of that page; its items are filled in for the service being shown:
    {service_name} {kind} {Kind} {deity} {deity_names} {duration} {priests} {price} {best_days}
    {payment_methods} {payment_note}
An item that uses a word with no value is hidden. [text with {word}] is shown only when the words inside have a value;
[online: text] only for online services. An item's “Number / value” limits it to: online, in person only, in person offered,
price shown, price on request, one package (a single fixed package), package choice (everything else).
"""
from django.utils.html import conditional_escape
from django.utils.safestring import mark_safe

OPTIONAL_WORDS = {"payment_note"}       # may be empty without hiding the item
CONDITIONS = {"online": "online", "in person only": "in_person_only", "price shown": "price_shown",
              "price on request": "price_hidden", "in person offered": "in_person", "one package": "one_package",
              "package choice": "package_choice"}


def _money(value):
    from core.templatetags.site_tags import money
    return money(value)


def service_values(service, site, words=None):
    words = words or {}
    deity = service.deity
    methods = [label for _, label in site.payment_methods] if site else []
    if len(methods) > 1:
        methods_text = ", ".join(methods[:-1]) + words.get("or_word", " or ") + methods[-1]
    else:
        methods_text = "".join(methods)
    price = ""
    if not service.price_hidden:
        price = conditional_escape(_money(service.min_price))
        if service.has_range:
            price = mark_safe(price + conditional_escape(words.get("to_word", " to ")) + conditional_escape(_money(service.top_price)))
    return {
        "service_name": service.name, "kind": service.kind.lower(), "Kind": service.kind.title(),
        "deity": deity["title"] if deity else "",
        "deity_names": ", ".join(deity["names"][:4]) if deity else "",
        "duration": service.display_duration, "priests": service.pandit_summary_with(words), "price": price,
        "best_days": "; ".join(f"{label} – {value}" for label, value in deity["days"]) if deity else "",
        "payment_methods": methods_text, "payment_note": (site.payment_note if site else "") or "",
        # conditions
        "online": service.online_enabled, "in_person_only": not service.online_enabled,
        "price_shown": not service.price_hidden, "price_hidden": service.price_hidden,
        "in_person": service.offline_enabled, "one_package": service.one_package, "package_choice": not service.one_package,
    }


def service_labels():
    """The fixed words of the service page: admin → Service page (every Homam / Pooja) → Labels on every service page."""
    from core.models import Section
    from core.section_words import defaults
    sec = Section.objects.filter(page__slug="service-page", layout="sp_labels").first()
    return sec.w if sec else defaults("sp_labels")


def service_page_parts(service, site, words=None):
    """{layout: box} for the service page; a box that is hidden in the admin is missing."""
    from core.page_parts import page_parts
    return page_parts("service-page", service_values(service, site, words), CONDITIONS, OPTIONAL_WORDS)
