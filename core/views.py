from django.urls import reverse
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from bookings.emails import send_enquiry_email
from services.models import Service

from .forms import ContactForm, contact_words
from .models import City, Country, Event, GalleryImage, HeroSlide, Mantra, Page, PolicyPage, Section, SiteSettings

# enquiry form messages (Contact page SEO document)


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
    from services.views import _tz_cities
    from .forms import EventNotifyForm
    today = timezone.localdate()
    qs = Event.objects.filter(is_active=True).select_related("service")
    upcoming = [e for e in qs if not e.end_date or e.end_date >= today]
    # the form's words: admin → Website Pages → Events → “Never Miss a Sacred Event” → its items
    words = {}
    for sec in Section.objects.filter(page__slug="events", layout="ev_notify", is_active=True).prefetch_related("items")[:1]:
        words = {(i.value or "").strip().lower(): i.title for i in sec.active_items if i.title}
    notify_form = EventNotifyForm(request.POST or None, words=words)
    if request.method == "POST":
        if notify_form.is_valid():
            send_enquiry_email(notify_form.save())
            messages.success(request, words.get("thanks", "Thank you! We will message you as soon as booking opens for our next event."))
            return redirect(reverse("core:events") + "#notify")
        messages.error(request, words.get("error", "Please add your name, a WhatsApp number or email, and your country."))
    return render_page(request, "pages/events/index.html", "events", "Events",
                       {"events": upcoming, "notify_form": notify_form, "tz_cities": _tz_cities()})


def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug, is_active=True)
    featured = Section.objects.filter(page__slug="events", layout="ev_featured").first()
    return render_page(request, "pages/events/detail.html", "events", "Events",
                       {"event": event, "back_text": featured.button2_text if featured else ""})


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


def _globe_data():
    """Countries with their visible cities, the in-person home city, and the pins for the gold globes."""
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
    return countries, regions, home, total, globe_pins


def locations(request):
    """Every block on this page is a Page Section (loc_* designs); this only hands them the location data."""
    countries, regions, home, total, globe_pins = _globe_data()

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


def country_detail(request, country):
    """Country page (/locations/usa/): its own text, time zones of its cities, how online pooja works, Sankalpam details,
    payment methods, Prasadam delivery, popular online services and an FAQ."""
    from services.models import Service
    from .overseas import ONLINE_STEPS, SANKALPAM_DETAILS, country_faq, country_parts, time_rows
    site = SiteSettings.load()
    cities = list(country.cities.filter(is_active=True))
    rows, seen = [], set()
    for row in time_rows(cities):   # one row per different time difference (New York and Miami say the same)
        if row["offset"] not in seen:
            seen.add(row["offset"])
            rows.append(row)
    chosen = country.services.filter(is_active=True)
    services = chosen if chosen.exists() else Service.objects.filter(is_active=True)
    if not any(c.in_person_available for c in cities):
        services = services.filter(online_enabled=True)
    online_count = services.filter(online_enabled=True).count()
    services = services.select_related("category").prefetch_related("packages").order_by("-is_featured", "order", "name")[:8]
    others = Country.objects.filter(is_active=True).exclude(pk=country.pk).exclude(slug__isnull=True).exclude(slug="")
    return render_page(request, "pages/locations/country.html", "locations", "Locations", {
        "country": country, "cities": cities,
        "globe_pins": _globe_data()[4], "globe_focus": country.pk if country.map_longitude is not None else "",
        "banner_url": country.banner_image.url if country.banner_image else "", "banner_alt": country.banner_image_alt,
        "main_city": next((c for c in cities if c.time_zone), None), "online_count": online_count,
        "banner_crumbs": [(_locations_name(), reverse("core:locations")), (country.name, "")], "time_rows": rows, "services": services, "other_countries": others,
        "online_steps": ONLINE_STEPS, "sankalpam_details": SANKALPAM_DETAILS,
        "ships_prasadam": site.ships_prasadam_to(country),
        "faq": country_faq(country, site, rows),
        "in_person": any(c.in_person_available for c in cities),
        "parts": country_parts(country, site, rows=rows, in_person=any(c.in_person_available for c in cities),
                               main_city=next((c for c in cities if c.time_zone), None)),
        "show_whatsapp_cta": True,
    })


def location_detail(request, slug):
    """City page – Figma shows it as the services shop (filters + grid) for that city. A country's web address name
    (e.g. usa) opens the country page instead."""
    from services.views import service_listing
    from .overseas import ONLINE_STEPS, SANKALPAM_DETAILS, country_parts, time_difference
    city = City.objects.select_related("country").filter(slug=slug, is_active=True).first()
    if city is None:
        country = get_object_or_404(Country, slug=slug, is_active=True)
        return country_detail(request, country)
    from bookings.cart import set_location
    set_location(request, city)   # services added to the cart from here are booked for this city
    # nothing ticked under "Services available here" = every active service; tick some to limit this city
    services = city.available_services()
    # banner picture: the Services page banner, so a city page looks like the Services page
    banner = get_page("services", "Services").banner_image
    tz = time_difference(city.time_zone) if city.time_zone else None
    if city.in_person_available:
        subtitle = (f"Our Shastrigal perform Homams and Poojas in person across {city.name}, at your home, office or a temple – "
                    "and every online service is available too.")
    elif tz:
        subtitle = (f"Performed by our Shastrigal in Chennai and joined live on Zoom or Google Meet. {city.name} is "
                    f"{tz['diff_phrase']} – a 7:00 AM Homam in Chennai is {tz['local_start']} for you.")
    else:
        subtitle = f"Performed by our Shastrigal in Chennai and joined live from {city.name} on Zoom or Google Meet."
    site = SiteSettings.load()
    country = city.country
    crumbs = [(_locations_name(), reverse("core:locations"))]
    if country.slug:
        crumbs.append((country.name, country.get_absolute_url()))
    return service_listing(request, services, page=get_page("locations", "Locations"), extra={
        "city": city,
        "city_tz": tz,
        "banner_url": banner.url if banner else "",
        "banner_title": city.heading or (f"Services in {city.name}" if city.in_person_available else f"Online Homam & Pooja in {city.name}"),
        "banner_subtitle": subtitle,
        "banner_crumbs": crumbs + [(city.name, "")],
        "online_steps": ONLINE_STEPS, "sankalpam_details": SANKALPAM_DETAILS,
        "ships_prasadam": site.ships_prasadam_to(country),
        "nearby": city.country.cities.filter(is_active=True).exclude(pk=city.pk),
        "parts": country_parts(country, site, in_person=city.in_person_available, city=city, city_tz=tz),
    })


def _locations_name():
    """The Locations page's name in the path under the banner (admin → Locations → Name in top menu / Title)."""
    p = Page.objects.filter(slug="locations").first()
    return (p.menu_title or p.title) if p else "Locations"


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            enquiry = form.save()
            send_enquiry_email(enquiry)
            messages.success(request, contact_words()["thanks"])
            return redirect(request.POST.get("next") or "core:contact")
        messages.error(request, contact_words()["fix"])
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
            messages.success(request, contact_words()["thanks"])
            return redirect(request.path)
        messages.error(request, contact_words()["fix"])
    else:
        prefill = next((s.extra_text for s in sections if s.layout == "enquiry_split" and s.extra_text), "")
        if prefill:
            form = ContactForm(initial={"pooja_name": prefill})
    category = ServiceCategory.objects.filter(slug=slug, is_active=True).first()
    return render(request, "pages/custom/index.html", {
        "page": page, "sections": sections, "contact_form": form, "category": category,
        "nav_active": "locations" if category else "",
    })


def policy_page(request, slug):
    """Terms & Conditions, Privacy Policy … – text from admin → Policy Pages."""
    policy = get_object_or_404(PolicyPage, slug=slug, is_active=True)
    return render(request, "pages/policy/detail.html", {"policy": policy})


def page_not_found(request, exception=None):
    return render(request, "404.html", status=404)

