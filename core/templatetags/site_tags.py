from django.db.models import Q
from django import template
from django.template.loader import select_template

register = template.Library()

# Pages whose section designs can be reused on any other page (e.g. new pages made in admin)
SECTION_HOMES = ["home", "about", "contact", "gallery"]


@register.simple_tag(takes_context=True)
def render_section(context, section):
    """Page-wise template first (templates/pages/<page>/sections/<layout>.html), shared fallback second."""
    names = [f"pages/{section.page.slug}/sections/{section.layout}.html", f"sections/{section.layout}.html"]
    names += [f"pages/{p}/sections/{section.layout}.html" for p in SECTION_HOMES]
    tpl = select_template(names)
    flat = context.flatten()
    flat["section"] = section
    return tpl.render(flat, context.get("request"))


@register.filter
def inr(value):
    """12345.5 -> 12,345 (Indian grouping)."""
    try:
        n = int(round(float(value)))
    except (TypeError, ValueError):
        return value
    s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return ("-" if n < 0 else "") + s


@register.filter
def paragraphs(text):
    return [p.strip() for p in (text or "").split("\n\n") if p.strip()]


@register.filter
def lines(text):
    return [p.strip() for p in (text or "").splitlines() if p.strip()]


@register.simple_tag
def get_reviews():
    from core.models import Testimonial
    return Testimonial.objects.filter(is_active=True)


@register.simple_tag
def get_videos(page_slug):
    from core.models import Video
    qs = Video.objects.filter(is_active=True)
    return qs.filter(show_on_gallery=True) if page_slug == "gallery" else qs.filter(show_on_home=True)


@register.simple_tag
def get_gallery():
    from core.models import GalleryImage
    return GalleryImage.objects.filter(is_active=True)


@register.simple_tag
def get_services(section):
    from services.models import Service
    qs = Service.objects.filter(is_active=True).prefetch_related("packages")
    qs = qs.filter(category=section.service_category) if section.service_category_id else qs.filter(is_featured=True)
    return qs[: section.item_limit] if section.item_limit else qs


@register.filter
def email_break(value):
    """Allow a long e-mail address to wrap after the @ (as in the design)."""
    from django.utils.html import escape
    from django.utils.safestring import mark_safe
    return mark_safe(escape(value or "").replace("@", "@<wbr>"))


@register.filter
def fancy_amp(value):
    """Wrap “&” in a span so headings can show the decorative italic ampersand from the design."""
    from django.utils.html import escape
    from django.utils.safestring import mark_safe
    return mark_safe(escape(value).replace("&amp;", '<span class="amp">&amp;</span>'))


@register.filter
def rich(text):
    """Escape text, then turn **words** into bold red highlights (used by the page-intro design)."""
    import re
    from django.utils.html import escape
    from django.utils.safestring import mark_safe
    return mark_safe(re.sub(r"\*\*(.+?)\*\*", r'<strong class="hl-red">\1</strong>', escape(text or "")))


@register.simple_tag
def category_services(slug):
    from services.models import Service
    return Service.objects.filter(Q(category__slug=slug) | Q(also_categories__slug=slug), is_active=True).distinct().prefetch_related("packages")


@register.filter
def inr2(value):
    """11500 -> 11,500.00 (Indian grouping, two decimals) – Online Pooja prices."""
    try:
        v = round(float(value), 2)
    except (TypeError, ValueError):
        return value
    return f"{inr(int(v))}.{round((v - int(v)) * 100):02d}"
