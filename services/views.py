from decimal import Decimal, InvalidOperation

from django.core.paginator import Paginator
from django.db.models import Max, Min, Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from core.views import get_page

from .content import ONLINE_STEPS
from .page_parts import service_labels, service_page_parts
from core.models import SiteSettings
from .models import offers_for
from .models import Service, ServiceCategory

SORTS = {
    "default": ("order", "name"),
    "popular": ("-is_featured", "order", "name"),
    "price_low": ("price",),
    "price_high": ("-price",),
    "name": ("name",),
    "newest": ("-created_at",),
}


RENAMED_CATEGORIES = {"astrology-solutions": "parihara-homam-pooja"}   # old links keep working

def _decimal(value):
    try:
        return Decimal(value)
    except (InvalidOperation, TypeError):
        return None


def service_list(request):
    from bookings.cart import clear_location
    clear_location(request)   # plain Services page = no particular city
    # Services page lists every active service
    return service_listing(request, Service.objects.filter(is_active=True))


def service_listing(request, base_qs, extra=None, page=None, default_sort=SORTS["default"]):
    """Shared shop view: the Services page and every city page (Figma: same filter + grid layout)."""
    qs = base_qs.select_related("category").prefetch_related("packages")
    # rituals per category for the filter list, e.g. “Navagraha Homams (10)” (main + extra categories, counted once)
    cat_counts = {}
    for sid, slug in list(qs.values_list("id", "category__slug")) + list(qs.values_list("id", "also_categories__slug")):
        if slug:
            cat_counts.setdefault(slug, set()).add(sid)
    bounds = qs.aggregate(lo=Min("price"), hi=Max("price"), hi2=Max("max_price"))
    price_floor = int(bounds["lo"] or 0)
    price_ceiling = int(max(bounds["hi"] or 0, bounds["hi2"] or 0) or 50000)

    q = request.GET.get("q", "").strip()
    mode = request.GET.get("mode", "")
    selected = [RENAMED_CATEGORIES.get(c, c) for c in request.GET.getlist("category") if c]
    max_price = _decimal(request.GET.get("max_price"))
    sort = request.GET.get("sort", "default")

    if q:
        # every word must match the name, description or category, e.g. "japam", "ganapathi homam", "ceremonies"
        for word in q.split():
            qs = qs.filter(Q(name__icontains=word) | Q(short_description__icontains=word) | Q(description__icontains=word)
                           | Q(category__name__icontains=word) | Q(also_categories__name__icontains=word)
                           | Q(sku__icontains=word))
        qs = qs.distinct()
    if mode in ("online", "offline"):
        qs = qs.filter(mode__in=[mode, "both"])
    if selected:
        qs = qs.filter(Q(category__slug__in=selected) | Q(also_categories__slug__in=selected)).distinct()
    if max_price is not None:
        qs = qs.filter(price__lte=max_price)
    qs = qs.order_by(*(default_sort if sort == "default" else SORTS.get(sort, default_sort)))

    paginator = Paginator(qs, 12)   # 12 = full rows with 3, 2 or 1 cards per row
    page_obj = paginator.get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)

    categories = list(ServiceCategory.objects.filter(is_active=True))
    for cat in categories:
        cat.n = len(cat_counts.get(cat.slug, ()))
    ctx = {
        "page": page or get_page("services", "Services"),
        "selected_names": [c.name for c in categories if c.slug in selected],
        "page_obj": page_obj,
        # short page list: 1 2 3 … 10 (instead of every page number)
        "page_range": paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1),
        "total": paginator.count,
        "categories": categories,
        "selected": selected, "q": q, "mode": mode, "sort": sort,
        "max_price": int(max_price) if max_price is not None else price_ceiling,
        "price_floor": price_floor, "price_ceiling": price_ceiling,
        "querystring": params.urlencode(),
        "sorts": [("default", "Default Sorting"), ("popular", "Popular"), ("price_low", "Price: Low to High"),
                  ("price_high", "Price: High to Low"), ("name", "Name A–Z"), ("newest", "Newest")],
    }
    ctx.update(extra or {})
    return render(request, ctx.pop("template", "pages/services/index.html"), ctx)


def service_detail(request, slug):
    service = get_object_or_404(
        Service.objects.select_related("category").prefetch_related("packages", "gallery"), slug=slug, is_active=True)
    related = service.suggested_services(4)
    deity = service.deity
    labels = service_labels()
    return render(request, "pages/services/detail.html", {
        "page": get_page("services", "Services"), "service": service, "related": related,
        "deity": deity, "deity_mantra": _deity_mantra(deity),
        "online_steps": ONLINE_STEPS, "offers": offers_for(service),
        "parts": service_page_parts(service, SiteSettings.load(), labels),
        "L": labels, "rows": service.package_rows_with(labels), "priests": service.pandit_summary_with(labels),
        "posts": service.blog_posts.filter(is_published=True, published_on__lte=timezone.localdate())[:3],
    })


def _deity_mantra(deity):
    """A mantra from the Mantra Library for this deity (admin → Mantras, “Deity” field), e.g. Lord Ganesha."""
    if not deity:
        return None
    from core.models import Mantra
    words_here = " ".join([deity["title"], *deity["names"]]).lower()
    for m in Mantra.objects.filter(is_active=True).exclude(deity=""):
        words = [w for w in m.deity.lower().split() if w not in ("lord", "goddess", "sri", "devi")]
        if words and all(w in words_here for w in words):
            return m
    return None


def online_pooja(request):
    """Online Pooja page (Figma): services that can be done online, with search, category & sort on one bar."""
    from bookings.cart import clear_location
    from core.models import SiteSettings
    from core.overseas import ONLINE_STEPS, SANKALPAM_DETAILS
    from core.views import get_page
    clear_location(request)   # online pooja is not tied to a city
    page = get_page("online-pooja", "Online Pooja")
    return service_listing(request, Service.objects.filter(is_active=True, mode__in=["online", "both"]), page=page, default_sort=("online_order", "order", "name"),
                           extra={"template": "pages/services/online.html", "sections": page.active_sections,
                                  "online_steps": ONLINE_STEPS, "sankalpam_details": SANKALPAM_DETAILS,
                                  "ships_prasadam": SiteSettings.load().prasadam_shipping,
                                  "tz_cities": _tz_cities(), "abroad_countries": _abroad_countries()})


def _tz_cities():
    """Cities with a time zone, for the “Find Your Time” clock (admin → Locations → Cities)."""
    from core.models import City
    return list(City.objects.filter(is_active=True, country__is_active=True).exclude(time_zone="")
                .select_related("country").order_by("country__order", "order", "name")
                .values("name", "time_zone", "country__name"))


def _abroad_countries():
    """Country pages outside India, linked from the Online Pooja banner (admin → Locations → Countries)."""
    from core.models import Country
    return [c for c in Country.objects.filter(is_active=True).order_by("order", "name") if c.name.lower() != "india"]
