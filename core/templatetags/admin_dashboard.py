from django import template
from django.db.models import Prefetch

from core.models import Page, Section

register = template.Library()


@register.simple_tag
def website_pages():
    """Every page with its sections in page order, for the admin home dashboard."""
    from django.db.models import Count
    return (Page.objects.order_by("menu_order", "id").annotate(n_texts=Count("wordings", distinct=True))
            .prefetch_related(Prefetch("sections", queryset=Section.objects.order_by("order", "id"))))


@register.simple_tag
def booking_stats():
    """Numbers for the “Bookings at a glance” panel on the admin home page."""
    import datetime

    from django.db.models import Count, F, Q, Sum
    from django.utils import timezone

    from bookings.models import Booking, BookingItem
    from core.models import ContactEnquiry

    now = timezone.localtime()
    today = now.date()
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = day_start.replace(day=1)

    all_b = Booking.objects.all()
    paid = all_b.filter(payment_status="paid")
    money = lambda qs: qs.aggregate(s=Sum("total"))["s"] or 0

    # last 12 months, oldest first (table shows the last 6, chart all 12)
    months, start = [], month_start
    for _ in range(12):
        nxt = (start + datetime.timedelta(days=32)).replace(day=1)
        qs = all_b.filter(created_at__gte=start, created_at__lt=nxt)
        months.append({"label": start.strftime("%b %Y"), "short": start.strftime("%b"), "bookings": qs.count(),
                       "paid": qs.filter(payment_status="paid").count(),
                       "revenue": money(qs.filter(payment_status="paid"))})
        start = (start - datetime.timedelta(days=1)).replace(day=1)
    months.reverse()
    chart = [{"label": m["label"], "short": m["short"], "bookings": m["bookings"], "paid": m["paid"],
              "revenue": float(m["revenue"])} for m in months]
    months = months[-6:]
    top_rev = max([m["revenue"] for m in months] + [1])
    for m in months:
        m["pct"] = round(float(m["revenue"]) * 100 / float(top_rev)) if m["revenue"] else 0

    return {
        "total": all_b.count(),
        "paid": paid.count(),
        "pending": all_b.filter(payment_status="pending").count(),
        "failed": all_b.filter(payment_status="failed").count(),
        "refunded": all_b.filter(payment_status="refunded").count(),
        "revenue": money(paid),
        "month_revenue": money(paid.filter(paid_at__gte=month_start)),
        "month_paid": paid.filter(paid_at__gte=month_start).count(),
        "today": all_b.filter(created_at__gte=day_start).count(),
        "today_paid": paid.filter(paid_at__gte=day_start).count(),
        "online": paid.filter(mode="online").count(),
        "offline": paid.filter(mode="offline").count(),
        "to_schedule": paid.filter(status="confirmed").count(),
        "upcoming": paid.filter(preferred_date__gte=today).exclude(status__in=["completed", "cancelled"])
                        .order_by("preferred_date")[:6],
        "recent": all_b.order_by("-created_at")[:8],
        "top_services": BookingItem.objects.filter(booking__payment_status="paid")
                        .values("service_name").annotate(n=Sum("quantity"), amount=Sum(F("price") * F("quantity")))
                        .order_by("-n", "-amount")[:5],
        "top_locations": paid.exclude(chosen_location="").values("chosen_location")
                         .annotate(n=Count("id")).order_by("-n")[:5],
        "new_enquiries": ContactEnquiry.objects.filter(status="new").count(),
        "months": months,
        "chart": chart,
        "month_start": month_start.isoformat(),   # with time zone, so the admin filter matches exactly
        "today_iso": today.isoformat(),
    }


# Plain-language cards for the admin home and the left menu, instead of Django's model list.
# (object name → title, what you change there). Anything not listed goes to “Other”.
ADMIN_GROUPS = [
    ("Whole website", [
        ("SiteSettings", "Logo, contact & footer", "Logo, phone numbers, e-mail, address, social links, payment and Prasadam notes, SEO."),
        ("HeroSlide", "Home banner slides", "The big sliding pictures and headlines at the top of the Home page."),
        ("Page", "Pages & their texts", "Every page with its banner, menu name, sections and all its words & labels."),
        ("PolicyPage", "Policy pages", "Terms, Privacy, Refund and other policy pages."),
    ]),
    ("Services & prices", [
        ("Service", "Services (Homam / Pooja)", "Each service: name, pictures, prices, Pandit options, description and FAQs."),
        ("ServiceCategory", "Service categories", "The groups services are listed under (Homam, Pooja, Japam …)."),
        ("FestivalOffer", "Festival offers", "Discount offers shown at the top of the website for a festival."),
    ]),
    ("Photos, videos & reviews", [
        ("GalleryImage", "Gallery photos", "Photos on the Gallery page – upload, caption and album."),
        ("Video", "Videos", "YouTube links and uploaded videos."),
        ("Testimonial", "Google reviews", "Customer reviews shown on the Home page."),
        ("Event", "Events", "Online pooja events with date, time and booking link."),
        ("Mantra", "Mantras", "The Mantras page library – text, meaning and audio."),
        ("Post", "Blog posts", "Articles on the Blog page."),
        ("BlogCategory", "Blog categories", "Topics the blog posts are grouped by."),
    ]),
    ("Places", [
        ("Country", "Countries", "Country pages (USA, UK …): heading, time zone, services offered."),
        ("City", "Cities & states", "City pages: in-person or online only, local contact, services."),
    ]),
    ("Customers", [
        ("Booking", "Bookings & payments", "Every booking with payment status, invoice and schedule."),
        ("ContactEnquiry", "Enquiries", "Messages sent from the Contact form."),
    ]),
    ("Advanced", [
        ("Wording", "Search all texts", "Find any word on the website and change it (the same texts as on each page)."),
        ("Section", "All sections (list)", "Every section of every page in one list – easier from the page cards above."),
        ("VideoSection", "Video sections (show / hide)", "Turn the video blocks on pages on or off."),
        ("User", "Admin users", "People who can sign in here, and their passwords."),
        ("Group", "User groups", "Permission groups for admin users."),
    ]),
]


@register.simple_tag
def admin_groups(app_list):
    """app_list (what this user may see) → [{"title", "items": [{"name", "desc", "url", "add_url"}]}]."""
    models = {m["object_name"]: m for app in app_list or [] for m in app["models"]}
    groups, used = [], set()
    for title, entries in ADMIN_GROUPS:
        items = []
        for obj, name, desc in entries:
            m = models.get(obj)
            if m and (m.get("admin_url") or m.get("view_only")):
                used.add(obj)
                items.append({"name": name, "desc": desc, "url": m.get("admin_url"), "add_url": m.get("add_url")})
        if items:
            groups.append({"title": title, "items": items})
    rest = [{"name": m["name"], "desc": "", "url": m.get("admin_url"), "add_url": m.get("add_url")}
            for obj, m in models.items() if obj not in used and m.get("admin_url")]
    if rest:
        groups.append({"title": "Other", "items": rest})
    return groups


@register.simple_tag
def nav_pages(request):
    """Left menu: every page; the sections of the page being edited are listed under it."""
    import re
    path = getattr(request, "path", "")
    current = None
    m = re.search(r"/core/page/(\d+)/", path)
    if m:
        current = int(m.group(1))
    m = re.search(r"/core/section/(\d+)/", path)
    if m:
        current = Section.objects.filter(pk=m.group(1)).values_list("page_id", flat=True).first()
    if "/core/section/add/" in path:
        page = request.GET.get("page", "")
        current = int(page) if page.isdigit() else None
    pages = list(Page.objects.order_by("menu_order", "id"))
    for p in pages:
        p.nav_open = p.pk == current
        p.nav_sections = list(p.sections.order_by("order", "id")) if p.nav_open else []
    return pages
