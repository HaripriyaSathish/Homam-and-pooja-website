"""{% txt %} and {% txtblock %} – see core/wording.py. Registered as a builtin (settings.TEMPLATES), no {% load %} needed."""
from django import template
from django.template.base import TokenType

from core import wording

register = template.Library()


def _page_slug(context, page):
    if page == "section":
        section = context.get("section")
        return section.page.slug if section is not None else "site-wide"
    return page


@register.simple_tag(takes_context=True)
def txt(context, page, default, **values):
    out, _ = wording.fill(wording.lookup(_page_slug(context, page), default, context.get("request")), values)
    return out


class TxtBlockNode(template.Node):
    def __init__(self, page, default, var, cols, values):
        self.page, self.default, self.var, self.cols, self.values = page, default, var, cols, values

    def render(self, context):
        values = {k: v.resolve(context) for k, v in self.values.items()}
        slug = _page_slug(context, self.page.resolve(context))
        is_list = self.cols is not None
        text = wording.lookup(slug, self.default, context.get("request"), is_list=is_list,
                              help_text=wording.CONDITION_HELP if is_list else "")
        if is_list:
            result = wording.fill_list(text, values, self.cols)
        else:
            result, _ = wording.fill(text, values)
        if self.var:
            context[self.var] = result
            return ""
        return result


def block_default(raw):
    lines = [l.strip() for l in raw.strip("\n").splitlines()]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return wording.clean_default("\n".join(lines))


@register.tag
def txtblock(parser, token):
    """{% txtblock "page" [as var] [cols=N] [name=value …] %}original text / one item per line{% endtxtblock %}"""
    bits = token.split_contents()[1:]
    if not bits:
        raise template.TemplateSyntaxError("txtblock needs a page")
    page = parser.compile_filter(bits.pop(0))
    var = cols = None
    values = {}
    while bits:
        b = bits.pop(0)
        if b == "as":
            var = bits.pop(0)
        elif "=" in b:
            k, v = b.split("=", 1)
            if k == "cols":
                cols = int(v)
            else:
                values[k] = parser.compile_filter(v)
        else:
            raise template.TemplateSyntaxError(f"txtblock: unexpected {b!r}")
    raw = []
    while True:
        tok = parser.next_token()
        if tok.token_type == TokenType.BLOCK and tok.contents == "endtxtblock":
            break
        if tok.token_type != TokenType.TEXT:
            raise template.TemplateSyntaxError("txtblock may contain only plain text")
        raw.append(tok.contents)
    return TxtBlockNode(page, block_default("".join(raw)), var, cols, values)


@register.simple_tag(takes_context=True)
def txtjs(context, page, default, **values):
    """Like {% txt %}, for text inside a <script> string: "{% txtjs "cart" "Please enter your name." %}"."""
    import html as _html
    from django.utils.safestring import mark_safe
    out, _ = wording.fill(wording.lookup(_page_slug(context, page), default, context.get("request")), values)
    text = _html.unescape(str(out))
    for a, b in (("\\", "\\\\"), ('"', '\\"'), ("'", "\\u0027"), ("\n", "\\n"), ("\r", ""),
                 ("<", "\\u003C"), (">", "\\u003E"), ("&", "\\u0026")):
        text = text.replace(a, b)
    return mark_safe(text)   # only what a JS string needs escaped – ordinary letters and dashes stay as typed
