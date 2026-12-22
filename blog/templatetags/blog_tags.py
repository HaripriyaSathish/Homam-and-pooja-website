import json
import re

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

FAQ_HEADING = re.compile(r"faq|frequently asked", re.I)
QUESTION = re.compile(r"^(?:q(?:uestion)?\s*\d*\s*[:.)-]\s*|\d+\s*[.)-]\s*)?(.+\?)$", re.I)


def _blocks(text):
    for block in (text or "").replace("\r\n", "\n").split("\n\n"):
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        if lines:
            yield lines


def _parse(text):
    """Post text → list of parts: ("h2", text) / ("ul", [items]) / ("p", [lines]) / ("faq", heading, [(q, [answer blocks])]).
    Under a heading containing “FAQ” or “Frequently asked”, a one-line paragraph ending in “?” (numbered or not) starts a
    question and the paragraphs after it are its answer, until the next question or heading."""
    parts, faq = [], None
    for lines in _blocks(text):
        if lines[0].startswith("## "):
            heading = lines[0][3:].strip()
            lines = lines[1:]
            if FAQ_HEADING.search(heading):
                faq = ("faq", heading, [])
                parts.append(faq)
            else:
                faq = None
                parts.append(("h2", heading))
            if not lines:
                continue
        if faq is not None:
            m = QUESTION.match(lines[0]) if len(lines[0]) < 250 else None
            if m:
                faq[2].append((m.group(1).strip(), []))
                lines = lines[1:]
                if not lines:
                    continue
            if faq[2]:
                faq[2][-1][1].append(lines)
                continue
        if all(ln.startswith("- ") for ln in lines):
            parts.append(("ul", [ln[2:] for ln in lines]))
        else:
            parts.append(("p", lines))
    # An FAQ heading with no questions under it is shown as a plain heading.
    return [("h2", p[1]) if p[0] == "faq" and not p[2] else p for p in parts]


def _block_html(lines):
    if all(ln.startswith("- ") for ln in lines):
        return "<ul>" + "".join(f"<li>{escape(ln[2:])}</li>" for ln in lines) + "</ul>"
    return "<p>" + "<br>".join(escape(ln) for ln in lines) + "</p>"


@register.filter
def blog_body(text):
    """Post text → HTML. Blank line = new paragraph, “## ” = heading, lines starting “- ” = bullet list; questions under an
    “FAQs” heading become open/close FAQ boxes. Everything is escaped, so no HTML typed in admin can break the page."""
    out = []
    for part in _parse(text):
        kind = part[0]
        if kind == "h2":
            out.append(f"<h2>{escape(part[1])}</h2>")
        elif kind == "ul":
            out.append("<ul>" + "".join(f"<li>{escape(i)}</li>" for i in part[1]) + "</ul>")
        elif kind == "p":
            out.append("<p>" + "<br>".join(escape(ln) for ln in part[1]) + "</p>")
        else:
            items = "".join(
                f'<details class="faq-item"{" open" if n == 0 else ""}><summary><span class="faq-q">{escape(q)}</span>'
                f'<span class="faq-toggle"><span class="ms" aria-hidden="true">expand_more</span></span></summary>'
                f'<div class="faq-a">{"".join(_block_html(b) for b in answer)}</div></details>'
                for n, (q, answer) in enumerate(part[2]))
            out.append(f'<section class="blog-faq"><h2><span class="ms" aria-hidden="true">quiz</span>{escape(part[1])}</h2>'
                       f'<div class="faq-list">{items}</div></section>')
    return mark_safe("\n".join(out))


@register.filter
def blog_faq_jsonld(text):
    """FAQPage structured data for the post's FAQ questions, or "" when it has none."""
    qa = [(q, " ".join(" ".join(ln.removeprefix("- ") for ln in b) for b in answer))
          for part in _parse(text) if part[0] == "faq" for q, answer in part[2]]
    qa = [(q, a) for q, a in qa if a]
    if not qa:
        return ""
    data = {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    js = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return mark_safe(f'<script type="application/ld+json">{js}</script>')
