from django.db.models import Q
from django import template
from django.template.loader import select_template

register = template.Library()

# Pages whose section designs can be reused on any other page (e.g. new pages made in admin)
SECTION_HOMES = ["home", "about", "contact", "gallery", "online-pooja"]


WORD_LAYOUTS = {"sv_search", "sv_filters", "sv_results", "sv_card", "bl_list", "bl_post", "ct_items", "ct_summary",
                "ck_steps", "ck_form", "ck_summary", "sp_labels"}


@register.simple_tag(takes_context=True)
def render_section(context, section):
    """Page-wise template first (templates/pages/<page>/sections/<layout>.html), shared fallback second."""
    if section.layout in WORD_LAYOUTS:      # holds words for a template, not a block of its own
        return ""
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
def counter_items(section):
    """Counters for a strip. On any page other than Home, the Home counters come first (same numbers on every page),
    followed by the strip's own extra counters (e.g. About Us: 50+ priests, 4 Vedas)."""
    items = list(section.active_items)
    if section.page.slug != "home":
        from core.models import SectionItem
        home = SectionItem.objects.filter(section__page__slug="home", section__layout="stats", is_active=True)
        items = list(home.order_by("order", "id")) + items
    return items


@register.filter
def with_value(items):
    """Counter items that have a real number (empty / 0 → left out)."""
    import re
    return [i for i in items if int(re.sub(r"\D", "", i.value or "") or 0) > 0]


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


@register.filter
def policy_text(text):
    """Policy page text → HTML. “## ” line = heading, “- ” line = bullet, **bold**, blank line = new paragraph."""
    import re
    from django.utils.html import escape
    from django.utils.safestring import mark_safe

    def inline(s):
        s = escape(s.strip())
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(https?://[^\s<]+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', s)
        s = re.sub(r"([\w.+-]+@[\w-]+\.[\w.]+)", r'<a href="mailto:\1">\1</a>', s)
        return s

    html, para, items = [], [], []

    def flush():
        if para:
            html.append("<p>" + "<br>".join(inline(p) for p in para) + "</p>"); para.clear()
        if items:
            html.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"); items.clear()

    for raw in (text or "").replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if not line:
            flush()
        elif line.startswith("## "):
            flush(); html.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith(("- ", "• ")):
            if para:
                flush()
            items.append(line[2:])
        else:
            if items:
                flush()
            para.append(line)
    flush()
    return mark_safe("\n".join(html))


@register.filter
def safe_json(value):
    """Python list/dict → JSON that is safe inside a <script> tag."""
    import json
    from django.utils.safestring import mark_safe
    return mark_safe(json.dumps(value).replace("<", "\u003c").replace(">", "\u003e").replace("&", "\u0026"))


def _money_span(value, decimals=0):
    from django.utils.safestring import mark_safe
    try:
        v = float(value)
    except (TypeError, ValueError):
        return value
    shown = inr2(v) if decimals else inr(v)
    dec = ' data-dec="2"' if decimals else ""
    return mark_safe(f'<span class="money notranslate" translate="no" data-inr="{v:.2f}"{dec}>₹{shown}</span>')


@register.filter
def money(value):
    """Price in ₹ that the currency switcher can show as $ / £ / S$: 11500 -> <span class="money" …>₹11,500</span>."""
    return _money_span(value)


@register.filter
def money2(value):
    """Like money, with two decimals (Online Pooja prices)."""
    return _money_span(value, 2)


@register.filter
def money_text(text):
    """Admin text such as “₹11,000” → a switchable price; any other text is shown as it is."""
    import re
    m = re.fullmatch(r"\s*(?:₹|Rs\.?|INR)\s*([\d,]+(?:\.\d+)?)\s*", str(text or ""))
    return _money_span(m.group(1).replace(",", "")) if m else text


@register.filter
def loc_count(value, counts):
    """Locations counters: “{regions}”, “{locations}” or “{services}” become the live number from the data
    (any other text, e.g. “2,585+”, is shown as typed)."""
    value = (value or "").strip()
    if value.startswith("{") and value.endswith("}") and counts:
        return counts.get(value[1:-1], "")
    return value


@register.simple_tag(takes_context=True)
def btn_href(context, link):
    """Button links typed in admin: “whatsapp” opens a WhatsApp chat with the site number, anything else is used as is."""
    link = (link or "").strip()
    if link.lower() == "whatsapp":
        site = context.get("site")
        num = getattr(site, "whatsapp_number", "") if site else ""
        return f"https://wa.me/{num}" if num else "/contact/"
    return link or "#"


@register.filter
def is_external(link):
    link = (link or "").strip().lower()
    return link == "whatsapp" or link.startswith("http")


@register.filter
def with_image(items):
    """Only the items that have a picture (sections that hide empty cards, e.g. Gallery – Preparing for the Fire)."""
    return [i for i in items if getattr(i, "image", None)]


@register.filter
def split(value, sep=","):
    """“a,b,c”|split → ['a', 'b', 'c'] (used for fixed lists in templates, e.g. the days of the week)."""
    return [p.strip() for p in str(value or "").split(sep)]


@register.filter
def item_for(items, title):
    """The first section item whose title matches (case-insensitive), or None."""
    t = str(title).strip().lower()
    return next((i for i in items if i.title.strip().lower() == t), None)


@register.simple_tag(takes_context=True)
def deco(context, name):
    """Address of a decorative picture: the one uploaded in admin → Website Settings, else static/img/<name>.webp."""
    from django.templatetags.static import static
    site = context.get("site")
    return (site.decoration_url(name) if site else "") or static(f"img/{name}.webp")


@register.simple_tag(takes_context=True)
def page_section(context, page_slug, layout):
    """The section of a page that holds a template's words, e.g. {% page_section "blog" "bl_list" as words %}.
    Read once per request. Returns None when it is missing or hidden (the template then keeps its own words)."""
    from core.models import Section
    request = context.get("request")
    cache = getattr(request, "_page_sections", None) if request else None
    if cache is None:
        cache = {}
        if request is not None:
            request._page_sections = cache
    key = (page_slug, layout)
    if key not in cache:
        cache[key] = Section.objects.filter(page__slug=page_slug, layout=layout, is_active=True).first()
    return cache[key]


@register.filter
def count_text(text, number):
    """“{count} min read” + 5 → “5 min read”."""
    return str(text or "").replace("{count}", str(number))


@register.filter
def split_at(text, marker):
    """“Prices in {currency} are approximate” | split_at:"{currency}" → ["Prices in ", " are approximate"]."""
    before, _, after = str(text or "").partition(marker)
    return [before, after]


@register.simple_tag(takes_context=True)
def section_words(context, page_slug, layout):
    """{key: title} from a section's items (key = the item's “Number / value”), plus key_text = its short text.
    {% section_words "services" "sv_filters" as fw %} … {{ fw.apply|default:"Apply Filters" }}"""
    sec = page_section(context, page_slug, layout)
    words = {}
    if sec is not None:
        for it in sec.active_items:
            key = (it.value or "").strip()
            if key:
                words[key] = it.title
                words[key + "_text"] = it.description
    return words


@register.filter
def word(words, key):
    """{{ words|word:"sort_popular" }} – a word from section_words (empty when missing)."""
    return (words or {}).get(key, "") if isinstance(words, dict) else ""


@register.simple_tag
def fill_words(text, **numbers):
    """{% fill_words "Showing {start}–{end} of {count}" start=1 end=12 count=40 %}"""
    text = str(text or "")
    for k, v in numbers.items():
        text = text.replace("{%s}" % k, str(v))
    return text
