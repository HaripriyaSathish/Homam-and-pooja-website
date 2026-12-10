from decimal import Decimal, InvalidOperation

from django.core.paginator import Paginator
from django.db.models import Max, Min, Q
from django.shortcuts import get_object_or_404, render

from core.views import get_page

from .content import ONLINE_STEPS
from .models import Service, ServiceCategory

SORTS = {
    "default": ("order", "name"),
    "price_low": ("price",),
    "price_high": ("-price",),
    "name": ("name",),
    "newest": ("-created_at",),
}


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
    bounds = qs.aggregate(lo=Min("price"), hi=Max("price"), hi2=Max("max_price"))
    price_floor = int(bounds["lo"] or 0)
    price_ceiling = int(max(bounds["hi"] or 0, bounds["hi2"] or 0) or 50000)

    q = request.GET.get("q", "").strip()
    mode = request.GET.get("mode", "")
    selected = [c for c in request.GET.getlist("category") if c]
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

    categories = ServiceCategory.objects.filter(is_active=True)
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
        "sorts": [("default", "Default Sorting"), ("price_low", "Price: Low to High"),
                  ("price_high", "Price: High to Low"), ("name", "Name A–Z"), ("newest", "Newest")],
    }
    ctx.update(extra or {})
    return render(request, ctx.pop("template", "pages/services/index.html"), ctx)


def service_detail(request, slug):
    service = get_object_or_404(
        Service.objects.select_related("category").prefetch_related("packages", "gallery"), slug=slug, is_active=True)
    related = Service.objects.filter(is_active=True, category=service.category).exclude(pk=service.pk).prefetch_related("packages")[:3]
    return render(request, "pages/services/detail.html", {
        "page": get_page("services", "Services"), "service": service, "related": related,
        "online_steps": ONLINE_STEPS,
    })


def online_pooja(request):
    """Online Pooja page (Figma): services that can be done online, with search, category & sort on one bar."""
    from bookings.cart import clear_location
    from core.views import get_page
    clear_location(request)   # online pooja is not tied to a city
    page = get_page("online-pooja", "Online Pooja")
    return service_listing(request, Service.objects.filter(is_active=True, mode__in=["online", "both"]), page=page, default_sort=("online_order", "order", "name"),
                           extra={"template": "pages/services/online.html", "sections": page.active_sections})
