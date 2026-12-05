from django import template
from django.db.models import Prefetch

from core.models import Page, Section

register = template.Library()


@register.simple_tag
def website_pages():
    """Every page with its sections in page order, for the admin home dashboard."""
    return Page.objects.prefetch_related(Prefetch("sections", queryset=Section.objects.order_by("order", "id")))
