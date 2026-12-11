from django.urls import reverse
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from bookings.emails import send_enquiry_email
from services.models import Service

from .forms import ContactForm
from .models import City, Country, Event, GalleryImage, HeroSlide, Mantra, Page

# enquiry form messages (Contact page SEO document)
ENQUIRY_THANKS = "Thank you for contacting Shastrigal. Our team will reach out soon about your Homam or Pooja enquiry."
ENQUIRY_FIX = "Please fill in your name, phone number and email address, then try again."


def get_page(slug, title=None):
    """Fetch a page record; built-in pages are created on first visit so the site never 404s."""
    page = Page.objects.filter(slug=slug).first()
    if page is None and slug in Page.SYSTEM_PAGES:
        page = Page.objects.create(slug=slug, title=title or slug.title(), menu_title=title or slug.title())
    return page


def render_page(request, template, slug, title, extra=None):
    page = get_page(slug, title)
    ctx = {"page": page, "sections": page.active_sections if page else [], "contact_form": ContactForm()}
    ctx.update(extra or {})
    return render(request, template, ctx)


def home(request):
    return render_page(request, "pages/home/index.html", "home", "Home", {
        "slides": HeroSlide.objects.filter(is_active=True),
    })


def about(request):
    return render_page(request, "pages/about/index.html", "about", "About Us")


def events(request):
    today = timezone.localdate()
    qs = Event.objects.filter(is_active=True).select_related("service")
    upcoming = [e for e in qs if not e.end_date or e.end_date >= today]
    return render_page(request, "pages/events/index.html", "events", "Events", {"events": upcoming})


def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug, is_active=True)
    return render_page(request, "pages/events/detail.html", "events", "Events", {"event": event})


def mantras(request):
    return render_page(request, "pages/mantras/index.html", "mantras", "Mantras",
                       {"mantras": Mantra.objects.filter(is_active=True)})


def mantra_detail(request, slug):
    mantra = get_object_or_404(Mantra, slug=slug, is_active=True)
    others = Mantra.objects.filter(is_active=True).exclude(pk=mantra.pk)[:3]
    return render_page(request, "pages/mantras/detail.html", "mantras", "Mantras", {"mantra": mantra, "others": others})


def gallery(request):
    return render_page(request, "pages/gallery/index.html", "gallery", "Gallery",
                       {"photos": GalleryImage.objects.filter(is_active=True)})


def locations(request):
    """Every block on this page is a Page Section (loc_* designs); this only hands them the location data."""
    countries = list(Country.objects.filter(is_active=True).prefetch_related("cities"))
    home, regions, total = None, [], 0
    for country in countries:
        country.active_cities = [c for c in country.cities.all() if c.is_active]
        total += len(country.active_cities)
        if not home:
            home = next((c for c in country.active_cities if c.in_person_available), None)
        if country.map_longitude is not None and country.map_latitude is not None:
            regions.append(country)
    # globe pins (banner globe + pointing globe): one per region with a map pin; the home-base region is the hub
    globe_pins = [{"id": c.pk, "name": c.name, "lon": c.map_longitude, "lat": c.map_latitude,
                   "hub": bool(home and c.pk == home.country_id), "count": len(c.active_cities),
                   "cities": " · ".join(x.name for x in c.active_cities)} for c in regions]

    page_sections = list(get_page("locations", "Locations").active_sections)
    services = next((s for s in page_sections if s.layout == "loc_services"), None)
    return render_page(request, "pages/locations/index.html", "locations", "Locations", {
        "sections": page_sections,
        "countries": countries,
        "regions": regions,
        "globe_pins": globe_pins,
        "home_city": home,
        "loc_counts": {"regions": len(countries), "locations": total,
                       "services": len(services.active_items) if services else 0},
        "upcoming_events": Event.objects.filter(is_active=True),
        "show_whatsapp_cta": True,
    })


def location_detail(request, slug):
    """City page – Figma shows it as the services shop (filters + grid) for that city."""
    from services.views import service_listing
    city = get_object_or_404(City.objects.select_related("country"), slug=slug, is_active=True)
    from bookings.cart import set_location
    set_location(request, city)   # services added to the cart from here are booked for this city
    # nothing ticked under "Services available here" = every active service; tick some to limit this city
    services = city.available_services()
    # banner picture: the Services page banner, so a city page looks like the Services page
    banner = get_page("services", "Services").banner_image
    return service_listing(request, services, page=get_page("locations", "Locations"), extra={
        "city": city,
        "banner_url": banner.url if banner else "",
        "banner_title": city.heading or (f"Services in {city.name}" if city.in_person_available else f"Online Homam & Pooja in {city.name}"),
        "banner_crumbs": [("Locations", reverse("core:locations")), (city.name, "")],
    })


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            enquiry = form.save()
            send_enquiry_email(enquiry)
            messages.success(request, ENQUIRY_THANKS)
            return redirect(request.POST.get("next") or "core:contact")
        messages.error(request, ENQUIRY_FIX)
    return render_page(request, "pages/contact/index.html", "contact", "Contact Us", {"contact_form": form})


def custom_page(request, slug):
    """Pages made in admin – also the pages behind Locations menu → Select Services (page name = category web name)."""
    from services.models import ServiceCategory

    page = get_object_or_404(Page, slug=slug, is_active=True)
    if page.is_system:
        return redirect(page.get_absolute_url())
    sections = list(page.active_sections)
    form = ContactForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            send_enquiry_email(form.save())
            messages.success(request, ENQUIRY_THANKS)
            return redirect(request.path)
        messages.error(request, ENQUIRY_FIX)
    else:
        prefill = next((s.extra_text for s in sections if s.layout == "enquiry_split" and s.extra_text), "")
        if prefill:
            form = ContactForm(initial={"pooja_name": prefill})
    category = ServiceCategory.objects.filter(slug=slug, is_active=True).first()
    return render(request, "pages/custom/index.html", {
        "page": page, "sections": sections, "contact_form": form, "category": category,
        "nav_active": "locations" if category else "",
    })


def page_not_found(request, exception=None):
    return render(request, "404.html", status=404)

