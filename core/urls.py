from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("events/", views.events, name="events"),
    path("events/<slug:slug>/", views.event_detail, name="event_detail"),
    path("mantras/", views.mantras, name="mantras"),
    path("mantras/<slug:slug>/", views.mantra_detail, name="mantra_detail"),
    path("gallery/", views.gallery, name="gallery"),
    path("locations/", views.locations, name="locations"),
    path("locations/<slug:slug>/", views.location_detail, name="location_detail"),
    path("contact/", views.contact, name="contact"),
    path("page/<slug:slug>/", views.custom_page, name="custom_page"),
    # Policy pages (admin → Policy Pages) at the top level: /privacy-policy/, /terms-and-conditions/ …  Keep last.
    path("<slug:slug>/", views.policy_page, name="policy_page"),
]
