from django.urls import reverse

from bookings.cart import Cart
from services.models import FestivalOffer, ServiceCategory

from .currency import currency_config
from .models import Country, Page, PolicyPage, SiteSettings


def site_context(request):
    if request.path.startswith("/admin/"):   # "/admin" alone still gets the site context (its 404 → redirect)
        return {}
    pages = list(Page.objects.filter(is_active=True))
    page_slugs = {p.slug for p in pages}
    categories = list(ServiceCategory.objects.filter(is_active=True, show_in_menu=True).order_by("menu_order", "order", "name"))
    for c in categories:  # a page with the same web name as the category → open that page, else the filtered shop
        c.menu_url = reverse("core:custom_page", args=[c.slug]) if c.slug in page_slugs else c.get_absolute_url() + "&nav=locations"
    site = SiteSettings.load()
    return {
        "site": site,
        "currency_config": currency_config(site) if site.currency_switcher_enabled else None,
        "menu_pages": [p for p in pages if p.show_in_menu and p.slug != "cart"],
        "footer_pages": [p for p in pages if p.show_in_footer and p.slug != "cart"],
        "policy_pages": PolicyPage.objects.filter(is_active=True, show_in_footer=True),
        "menu_categories": categories,
        "menu_countries": Country.objects.filter(is_active=True).prefetch_related("cities"),
        "cart_count": len(Cart(request)),
        "top_offer": FestivalOffer.objects.live().filter(show_in_top_bar=True).first(),
    }
