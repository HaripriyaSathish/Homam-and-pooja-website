"""Old website addresses: a page that is not found here is sent on (301) when the old address is listed in
admin → Old website addresses, so links and Google results for shastrigal.net keep working."""
from django.http import HttpResponsePermanentRedirect


class OldAddressRedirectMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code != 404 or request.method not in ("GET", "HEAD"):
            return response
        from .models import OldAddress
        hit = OldAddress.objects.filter(old_path=OldAddress.clean_path(request.path), is_active=True).first()
        if not hit or OldAddress.clean_path(hit.new_url) == OldAddress.clean_path(request.path):
            return response
        return HttpResponsePermanentRedirect(hit.new_url)


class SeoHeadMiddleware:
    """Adds to every public page's <head>, from the page's own title and description (both edited in admin):
    the canonical address, the share preview used by WhatsApp / Facebook / X (og: and twitter: tags), and
    on the Render test copy (*.onrender.com) a noindex tag, so Google never lists the test site."""
    SKIP = ("/admin/", "/static/", "/media/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if (response.status_code != 200 or request.method not in ("GET", "HEAD") or request.path.startswith(self.SKIP)
                or getattr(response, "streaming", False) or "text/html" not in response.get("Content-Type", "")):
            return response
        import re
        from html import escape, unescape
        body = response.content.decode(response.charset or "utf-8", "replace")
        head_end = body.find("</head>")
        if head_end < 0:
            return response
        head = body[:head_end]
        tags = []
        url = request.build_absolute_uri(request.path)
        if 'rel="canonical"' not in head:
            tags.append(f'<link rel="canonical" href="{escape(url)}">')
        if 'property="og:title"' not in head:
            m = re.search(r"<title>(.*?)</title>", head, re.S)
            title = unescape(m.group(1).strip()) if m else ""
            m = re.search(r'<meta name="description" content="([^"]*)"', head)
            desc = unescape(m.group(1).strip()) if m else ""
            from .models import SiteSettings
            site = SiteSettings.load()
            m = re.search(r'<img[^>]+src="(/media/(?!site/)[^"]+)"', body[head_end:])
            image = m.group(1) if m else (site.logo.url if site.logo else "")
            tags += [f'<meta property="og:type" content="{"article" if request.path.startswith("/blog/") and request.path != "/blog/" else "website"}">',
                     f'<meta property="og:url" content="{escape(url)}">',
                     f'<meta property="og:title" content="{escape(title)}">',
                     f'<meta property="og:description" content="{escape(desc)}">',
                     '<meta name="twitter:card" content="summary_large_image">']
            if site.site_name:
                tags.append(f'<meta property="og:site_name" content="{escape(site.site_name)}">')
            if image:
                tags.append(f'<meta property="og:image" content="{escape(request.build_absolute_uri(image))}">')
        if request.get_host().split(":")[0].endswith(".onrender.com") and 'name="robots"' not in head:
            tags.append('<meta name="robots" content="noindex, nofollow">')
            response["X-Robots-Tag"] = "noindex, nofollow"
        if tags:
            body = body[:head_end] + "  " + "\n  ".join(tags) + "\n" + body[head_end:]
            response.content = body.encode(response.charset or "utf-8")
            if response.has_header("Content-Length"):
                response["Content-Length"] = str(len(response.content))
        return response
