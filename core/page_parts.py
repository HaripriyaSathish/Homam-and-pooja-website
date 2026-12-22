"""Boxes shared by many pages (every service page, every country / city page), edited once in admin → Website Pages.

Each box is a Section of a helper page; its texts may use {words} that are filled in for the page being shown.
An item that uses a word with no value is hidden. [text with {word}] is shown only when the words inside have a value;
[condition: text] only when the condition holds. An item's “Number / value” limits it to some conditions
(several: separate with commas – all must hold).
"""
import re

from django.utils.html import conditional_escape
from django.utils.safestring import mark_safe

PLACEHOLDER = re.compile(r"\{(\w+)\}")
BRACKETS = re.compile(r"\[([^\[\]]*)\]")


def fill(text, values, conditions, optional=(), escape=True):
    """Fill {words}; returns None when a needed word has no value (the item is then hidden)."""
    esc = conditional_escape if escape else (lambda v: v)
    text = esc(text or "")

    def part(m):
        inner = m.group(1)
        cond = re.match(r"^\s*([a-z ]+?)\s*:\s?(.*)$", inner, re.S)
        if cond and cond.group(1) in conditions:
            return cond.group(2) if values.get(conditions[cond.group(1)]) else ""
        words = PLACEHOLDER.findall(inner)
        if not words:
            return m.group(0)
        return inner if all(values.get(w) for w in words) else ""
    text = BRACKETS.sub(part, text)
    for w in PLACEHOLDER.findall(text):
        if w in values and not values[w] and w not in optional:
            return None
    out = PLACEHOLDER.sub(lambda m: str(esc(values[m.group(1)])) if m.group(1) in values else m.group(0), text)
    return mark_safe(out) if escape else out


def holds(value, values, conditions):
    for cond in filter(None, (c.strip().lower() for c in (value or "").split(","))):
        if not values.get(conditions.get(cond, ""), False):
            return False
    return True


def block(section, values, conditions, optional=()):
    items = []
    for pos, it in enumerate(section.active_items):
        if not holds(it.value, values, conditions):
            continue
        title, text = fill(it.title, values, conditions, optional), fill(it.description, values, conditions, optional)
        if title is None or text is None:
            continue
        items.append({"pos": pos, "icon": it.icon, "title": title, "text": text, "column": (it.link or "1").strip(),
                      "key": (it.link or "").strip(),
                      "paras": [fill(p, values, conditions, optional) or "" for p in (it.description or "").split("\n\n")
                                if p.strip()],
                      "title_raw": fill(it.title, values, conditions, optional, escape=False),
                      "text_raw": fill(it.description, values, conditions, optional, escape=False)})
    return {"heading": fill(section.heading, values, conditions, optional) or "",
            "sub": fill(section.sub_heading, values, conditions, optional) or "",
            "tag": fill(section.tag_line, values, conditions, optional) or "",
            "paragraphs": [fill(p, values, conditions, optional) or "" for p in section.paragraphs],
            "button": fill(section.button_text, values, conditions, optional) or "", "items": items}


def page_parts(slug, values, conditions, optional=()):
    """{layout: box} for a helper page; a box hidden in the admin is missing."""
    from core.models import Page
    page = Page.objects.filter(slug=slug).first()
    if page is None:
        return {}
    return {s.layout: block(s, values, conditions, optional) for s in page.active_sections}
