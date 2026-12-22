"""Website wording: every text in the templates comes from the admin (Website Pages → <page> → Words & labels).

In a template:
    {% txt "home" "Book Now" %}                                   a text; the second argument is its original wording
    {% txt "service-page" "Book This {kind}" kind=kind_label %}  {words} are filled in from the arguments
    {% txt "section" "Message Us on WhatsApp" %}                  "section" = the page the current section is on
    {% txt "home" "Search…" as label %}                           store it in a variable instead of printing it
    {% txtblock "service-page" as faq cols=2 online=x %}…lines…{% endtxtblock %}
                                                                  a longer text or a list (one item per line)
Rows are created from the templates by `manage.py sync_wording` (run after every migrate) and, as a safety net, the
first time a text is shown. The stored text starts as the original wording, so nothing changes until someone edits it.

Inside a text:
    {name}                 filled in automatically (empty → removed; in a list the whole line is hidden)
    [ with {deity}]        optional part – shown only when every {word} inside it has a value
    [online: text]         shown only when the condition is true (see CONDITIONS)
A list line may start with a condition, e.g. "online: wifi | A quiet space | Choose a calm corner…".
"""
import hashlib
import html
import re

from django.utils.html import conditional_escape
from django.utils.safestring import mark_safe

PLACEHOLDER = re.compile(r"\{(\w+)\}")
OPTIONAL = re.compile(r"\[([^\[\]]*)\]")

# conditions a list line or an [..: ..] part can use: admin wording → argument name in the template
CONDITIONS = {
    "online": "online", "in person": "in_person", "online only": "online_only", "in person only": "in_person_only",
    "online and in person": "both", "price shown": "price_shown", "price on request": "price_hidden",
    "prasadam": "prasadam", "no prasadam": "no_prasadam", "time difference": "time_zone",
    "priests in person": "in_person_place", "online only place": "online_place", "international cards": "intl_cards",
}
_COND_LINE = re.compile(r"^\s*(" + "|".join(sorted(map(re.escape, CONDITIONS), key=len, reverse=True)) + r")\s*:\s*", re.I)

CONDITION_HELP = ("A line can start with a condition: " + ", ".join(f"“{c}:”" for c in CONDITIONS)
                  + " – the line is then shown only where that applies.")


def make_key(default):
    """The row's key: the original wording (long texts: first 200 characters + a short fingerprint)."""
    flat = " ".join(default.split())
    if len(flat) <= 240:
        return flat
    return flat[:200] + "… #" + hashlib.md5(default.encode("utf-8")).hexdigest()[:8]


def fingerprint(key):
    """md5 of the exact key – the database's unique code for a text (MySQL would treat “Call us” = “Call Us”)."""
    return hashlib.md5(key.encode("utf-8")).hexdigest()


def clean_default(raw):
    """Template text → stored text: entities decoded (&amp; → &), line breaks inside a sentence kept as they were."""
    return html.unescape(raw)


# ------------------------------------------------------------------------------------------------ lookup
_shared = {"rows": None, "at": 0.0}
SEEN = None   # sync_wording sets a set here to note every text the website still uses


def _all_rows(fresh=False):
    """Every wording row. Outside a page request (forms, e-mails) a copy is kept for a few seconds."""
    import time
    from .models import Wording
    if not fresh and _shared["rows"] is not None and time.monotonic() - _shared["at"] < 5:
        return _shared["rows"]
    rows = {(slug, key): text for slug, key, text in Wording.objects.values_list("page__slug", "key", "text")}
    _shared.update(rows=rows, at=time.monotonic())
    return rows


def lookup(page_slug, default, request=None, is_list=False, help_text=""):
    """The admin text for this original wording (creates the row the first time it is needed)."""
    key = make_key(default)
    if SEEN is not None:
        SEEN.add((page_slug, key))
    cache = getattr(request, "_wording_cache", None) if request is not None else None
    if cache is None:
        cache = _all_rows(fresh=request is not None)
        if request is not None:
            try:
                request._wording_cache = cache
            except AttributeError:
                pass
    if (page_slug, key) in cache:
        return cache[(page_slug, key)]
    _create(page_slug, key, default, is_list, help_text)
    cache[(page_slug, key)] = default
    return default


def _create(page_slug, key, default, is_list=False, help_text="", order=None):
    from .models import Page, Wording
    if SEEN is not None:
        SEEN.add((page_slug, key))
    page = _page(page_slug)
    if page is None:
        return
    defaults = {"text": default, "default": default, "is_list": is_list, "help": help_text}
    if order is not None:
        defaults["order"] = order
    try:
        Wording.objects.get_or_create(page=page, fingerprint=fingerprint(key), defaults={"key": key, **defaults})
    except Exception:   # two requests creating the same row at once
        pass


def _page(slug):
    from .models import Page
    page = Page.objects.filter(slug=slug).first()
    if page is None and slug in Page.TEXT_PAGES:
        title, _, pos = Page.TEXT_PAGES[slug]
        page, _ = Page.objects.get_or_create(slug=slug, defaults={
            "title": title, "show_in_menu": False, "show_in_footer": False, "menu_order": pos, "is_active": False})
    return page


# ------------------------------------------------------------------------------------------------ filling
def _flags(values):
    return {k for k, v in values.items() if isinstance(v, bool) and v}


def _has(values, name):
    v = values.get(name)
    return v not in (None, "", False) and not (isinstance(v, (list, tuple)) and not v)


def fill(text, values, *, strict=False):
    """Escape the admin text, fill in {words} and [optional parts]. Returns (safe html, ok).
    ok is False when a {word} outside an optional part has no value (lists hide such lines)."""
    flags = _flags(values)
    ok = True

    def optional(m):
        inner = m.group(1)
        cond = re.match(r"^\s*([a-z ]+?)\s*:\s?(.*)$", inner, re.S | re.I)
        if cond and cond.group(1).lower() in CONDITIONS:
            return cond.group(2) if CONDITIONS[cond.group(1).lower()] in flags else ""
        names = PLACEHOLDER.findall(inner)
        if not names:
            return m.group(0)   # ordinary square brackets in the text
        return inner if all(_has(values, n) for n in names) else ""

    text = OPTIONAL.sub(optional, text)
    parts, pos = [], 0
    for m in PLACEHOLDER.finditer(text):
        parts.append(conditional_escape(text[pos:m.start()]))
        name = m.group(1)
        if name in values and not isinstance(values[name], bool):
            if not _has(values, name):
                ok = False
            parts.append(conditional_escape(values[name] if values[name] is not None else ""))
        elif name in values:
            parts.append("")
        else:
            parts.append(conditional_escape(m.group(0)))   # unknown word: shown as typed, so a typo is noticed
        pos = m.end()
    parts.append(conditional_escape(text[pos:]))
    return mark_safe("".join(str(p) for p in parts)), ok


def fill_list(text, values, cols=1):
    """One item per non-empty line; columns split by “|”. Lines whose condition is false, or that use a {word} without a
    value, are left out. Returns a list of items (a string, or a list of `cols` strings)."""
    flags = _flags(values)
    items = []
    for line in text.splitlines():
        if not line.strip():
            continue
        m = _COND_LINE.match(line)
        if m:
            if CONDITIONS[m.group(1).lower()] not in flags:
                continue
            line = line[m.end():]
        out, ok = fill(line.strip(), values)
        if not ok:
            continue
        if cols > 1:
            cells = [c.strip() for c in str(out).split("|", cols - 1)]
            cells += [""] * (cols - len(cells))
            items.append([mark_safe(c) for c in cells])
        else:
            items.append(out)
    return items


def W(page_slug, default, request=None, **values):
    """Python side: the admin text for this wording, filled in, as plain text (for messages, subtitles …)."""
    out, _ = fill(lookup(page_slug, default, request), values)
    return html.unescape(str(out))


def WL(page_slug, default, **values):
    """Lazy W – for form labels and placeholders that are defined when the code loads."""
    from django.utils.functional import lazy
    return lazy(lambda: W(page_slug, default, **values), str)()


def W_list(page_slug, default, cols=1, request=None, **values):
    items = fill_list(lookup(page_slug, default, request, is_list=True, help_text=CONDITION_HELP), values, cols)
    unesc = lambda v: html.unescape(str(v))
    return [[unesc(c) for c in i] if isinstance(i, list) else unesc(i) for i in items]
