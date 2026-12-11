from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.templatetags.static import static as static_url
from django.urls import include, path
from django.views.generic import RedirectView

from bookings.emails import email_logo_png
from services import views as services_views

admin.site.site_header = "Homam & Pooja Services – Admin"
admin.site.site_title = "Homam & Pooja Admin"
admin.site.index_title = "Manage your website"

urlpatterns = [
    path("favicon.ico", RedirectView.as_view(url=static_url("img/favicon/favicon.ico"), permanent=True)),
    path("email-logo.png", email_logo_png, name="email_logo"),
    path("admin/", admin.site.urls),
    path("services/", include("services.urls")),
    path("online-pooja/", services_views.online_pooja, name="online_pooja"),
    path("blog/", include("blog.urls")),
    path("", include("bookings.urls")),
    path("", include("core.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif getattr(settings, "SERVE_MEDIA", False):   # Render test site: images come with the code
    from django.urls import re_path
    from django.views.static import serve
    urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})]

handler404 = "core.views.page_not_found"
