"""Collect every website text into admin → Website Pages → <page> → Words & labels.

    python manage.py sync_wording            renders every page once (nothing is sent or saved except the texts)
    python manage.py sync_wording --export   … and writes core/wording_defaults.json

core/wording_defaults.json is loaded after every `migrate` (core/apps.py), so a new database (e.g. Render) gets all
texts with their original wording straight away. Texts already edited in the admin are never overwritten.
"""
import ast
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

DEFAULTS_FILE = Path(__file__).resolve().parents[2] / "wording_defaults.json"
CODE_DIRS = ["core", "bookings", "services", "blog"]


class Command(BaseCommand):
    help = "Create the Words & labels rows for every text on the website (in page order)."

    def add_arguments(self, parser):
        parser.add_argument("--export", action="store_true", help="also write core/wording_defaults.json")
        parser.add_argument("--prune", action="store_true",
                            help="delete texts the website no longer uses (only ones never edited in the admin)")

    def handle(self, *args, export=False, prune=False, **opts):
        from core import wording
        from core.models import Wording
        wording.SEEN = set()
        try:
            self.render_pages()
            self.render_emails()
            self.scan_templates()
            self.scan_code()
            seen = wording.SEEN
        finally:
            wording.SEEN = None
        if prune:
            old = [w.pk for w in Wording.objects.select_related("page")
                   if (w.page.slug, w.key) not in seen and not w.is_changed]
            Wording.objects.filter(pk__in=old).delete()
            self.stdout.write(f"Removed {len(old)} texts the website no longer uses.")
        self.number_rows()
        self.stdout.write(f"Words & labels: {Wording.objects.count()} texts.")
        if export:
            write_defaults()
            self.stdout.write(f"Wrote {DEFAULTS_FILE.name}")

    # -------------------------------------------------------------------------------------------- pages
    def render_pages(self):
        from django.test import Client
        from django.test.utils import override_settings
        from core.models import City, Country, Event, Mantra, Page, PolicyPage
        from services.models import Service
        try:
            from blog.models import Post
        except ImportError:
            Post = None

        urls = ["/"]
        for page in Page.objects.filter(is_active=True).order_by("menu_order", "id"):
            if not page.is_text_page:
                urls.append(page.get_absolute_url())
        services = Service.objects.filter(is_active=True).order_by("id")
        urls += [s.get_absolute_url() for s in services[:4]]
        urls += [s.get_absolute_url() for s in services.filter(online_enabled=False)[:2]]
        urls += [s.get_absolute_url() for s in services.filter(price_confirmed=True, price_on_call=False)[:2]]
        urls += [s.get_absolute_url() for s in services.filter(price_on_call=True)[:1]]
        urls += [c.get_absolute_url() for c in Country.objects.filter(is_active=True).exclude(slug="")]
        urls += [c.get_absolute_url() for c in City.objects.filter(is_active=True, in_person_available=True)[:2]]
        urls += [c.get_absolute_url() for c in City.objects.filter(is_active=True, in_person_available=False)[:3]]
        urls += [m.get_absolute_url() for m in Mantra.objects.filter(is_active=True)[:1]]
        urls += [p.get_absolute_url() for p in PolicyPage.objects.filter(is_active=True)[:1]]
        if Post is not None:
            urls += [p.get_absolute_url() for p in Post.objects.filter(is_published=True)[:1]]
        try:
            from django.urls import reverse
            ev = Event.objects.exclude(slug="").first()
            if ev:
                urls.append(reverse("core:event_detail", args=[ev.slug]))
        except Exception:
            pass
        urls.append("/no-such-page-for-wording/")
        urls = list(dict.fromkeys(urls))

        host = next((h for h in settings.ALLOWED_HOSTS if h and "*" not in h and not h.startswith(".")), "localhost")
        with override_settings(ALLOWED_HOSTS=[host, "testserver"]):
            client = Client(HTTP_HOST=host)
            for url in urls:
                self._get(client, url)
            # cart, checkout and payment-free messages with one item in the cart
            item = services.filter(price_confirmed=True, price_on_call=False).first()
            if item:
                client.post(f"/cart/add/{item.pk}/")
                for url in ("/cart/", "/checkout/"):
                    self._get(client, url)
                client.post("/checkout/", {})          # shows the form's "please fill in" messages
                self._get(client, "/cart/")
        self.stdout.write(f"Rendered {len(urls)} pages.")

    def _get(self, client, url):
        try:
            r = client.get(url, follow=True)
            if r.status_code >= 500:
                self.stderr.write(f"  {url}: {r.status_code}")
        except Exception as exc:   # one broken page must not stop the rest
            self.stderr.write(f"  {url}: {exc}")

    # -------------------------------------------------------------------------------------------- e-mails
    def render_emails(self):
        from django.template.loader import render_to_string
        from bookings.models import Booking
        from core.models import ContactEnquiry as Enquiry, SiteSettings
        site = SiteSettings.load() if hasattr(SiteSettings, "load") else SiteSettings.objects.first()
        booking = Booking.objects.order_by("-id").first()
        if booking:
            ctx = {"booking": booking, "items": list(booking.items.all()), "site": site}
            for name in ("emails/booking_confirmation.html", "emails/booking_admin_alert.html"):
                try:
                    render_to_string(name, ctx)
                except Exception as exc:
                    self.stderr.write(f"  {name}: {exc}")
        enquiry = Enquiry.objects.order_by("-id").first()
        if enquiry:
            try:
                render_to_string("emails/enquiry_admin_alert.html", {"enquiry": enquiry, "site": site})
            except Exception as exc:
                self.stderr.write(f"  enquiry e-mail: {exc}")

    # -------------------------------------------------------------------------------------------- templates
    def scan_templates(self):
        """Texts that only show in some cases (404 page, optional e-mail lines…) – read straight from the templates."""
        import re
        from django.template.loader import select_template
        from core.models import Section
        from core.templatetags.site_tags import SECTION_HOMES
        from core.templatetags.wording_tags import block_default
        from core.wording import CONDITION_HELP, _create, make_key
        root = Path(settings.BASE_DIR) / "templates"
        tag = re.compile(r'\{% txt(?:js)? "([\w-]+)" "((?:[^"\\]|\\.)*)"')
        block = re.compile(r'\{% txtblock "([\w-]+)"([^%]*)%\}(.*?)\{% endtxtblock %\}', re.S)
        # which pages use each section template
        users = {}
        for sec in Section.objects.select_related("page"):
            names = [f"pages/{sec.page.slug}/sections/{sec.layout}.html", f"sections/{sec.layout}.html"]
            names += [f"pages/{p}/sections/{sec.layout}.html" for p in SECTION_HOMES]
            try:
                users.setdefault(select_template(names).origin.name, set()).add(sec.page.slug)
            except Exception:
                pass
        found = 0
        for path in sorted(root.rglob("*.html")):
            if "admin" in path.relative_to(root).parts:
                continue
            src = path.read_text(encoding="utf-8")
            texts = [(m.start(), m.group(1), m.group(2).replace('\\"', '"'), False) for m in tag.finditer(src)]
            texts += [(m.start(), m.group(1), block_default(m.group(3)), "cols=" in m.group(2)) for m in block.finditer(src)]
            for _, page, text, is_list in sorted(texts):
                pages = sorted(users.get(str(path), ())) if page == "section" else [page]
                for slug in pages:
                    _create(slug, make_key(text), text, is_list, CONDITION_HELP if is_list else "")
                    found += 1
        self.stdout.write(f"Found {found} texts in the templates.")

    # -------------------------------------------------------------------------------------------- code
    def scan_code(self):
        """W("page", "text") / WL(…) in the Python code: form messages, e-mail subjects, FAQ answers…"""
        from core.wording import _create, make_key
        found = 0
        for folder in CODE_DIRS:
            for path in sorted((Path(settings.BASE_DIR) / folder).rglob("*.py")):
                if "migrations" in path.parts:
                    continue
                tree = ast.parse(path.read_text(encoding="utf-8"))
                consts = {t.id: n.value.value for n in tree.body if isinstance(n, ast.Assign)
                          for t in n.targets if isinstance(t, ast.Name)
                          and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)}
                for node in ast.walk(tree):
                    if not isinstance(node, ast.Call):
                        continue
                    name = getattr(node.func, "id", None)
                    if name in ("W", "WL") and len(node.args) >= 2 and isinstance(node.args[0], ast.Constant):
                        page, arg = node.args[0].value, node.args[1]
                    elif name == "w" and path.name == "overseas.py" and node.args:   # country_faq's short helper
                        page, arg = "country-page", node.args[0]
                    else:
                        continue
                    text = arg.value if isinstance(arg, ast.Constant) else consts.get(getattr(arg, "id", None))
                    if isinstance(text, str):
                        _create(page, make_key(text), text)
                        found += 1
        self.stdout.write(f"Found {found} texts in the code.")

    def number_rows(self):
        """Order inside each page = the order the texts first appeared (top of the page first)."""
        from core.models import Wording
        last = None
        for i, row in enumerate(Wording.objects.order_by("page_id", "id")):
            if row.page_id != last:
                last, n = row.page_id, 0
            n += 1
            if row.order != n:
                Wording.objects.filter(pk=row.pk).update(order=n)


def write_defaults():
    from core.models import Wording
    rows = [{"page": w.page.slug, "key": w.key, "default": w.default, "is_list": w.is_list, "help": w.help,
             "order": w.order} for w in Wording.objects.select_related("page").order_by("page__slug", "order", "id")]
    DEFAULTS_FILE.write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")


def load_defaults(verbosity=1):
    """Create the rows that are missing (after migrate). Edited texts are left alone."""
    from core.models import Page, Wording
    from core.wording import _page, fingerprint
    if not DEFAULTS_FILE.exists():
        return 0
    rows = json.loads(DEFAULTS_FILE.read_text(encoding="utf-8"))
    have = set(Wording.objects.values_list("page__slug", "key"))
    pages, new = {}, []
    for r in rows:
        if (r["page"], r["key"]) in have:
            continue
        if r["page"] not in pages:
            pages[r["page"]] = _page(r["page"]) or Page.objects.filter(slug=r["page"]).first()
        page = pages[r["page"]]
        if page is None:
            continue
        new.append(Wording(page=page, key=r["key"], fingerprint=fingerprint(r["key"]), text=r["default"], default=r["default"], is_list=r["is_list"],
                           help=r["help"], order=r["order"]))
    Wording.objects.bulk_create(new, ignore_conflicts=True)
    if verbosity and new:
        print(f"  Words & labels: added {len(new)} texts with their original wording.")
    return len(new)
