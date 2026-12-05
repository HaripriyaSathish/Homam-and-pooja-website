from django import template
from django.db.models import Prefetch

from core.models import Page, Section

register = template.Library()


@register.simple_tag
def website_pages():
    """Every page with its sections in page order, for the admin home dashboard."""
    return Page.objects.prefetch_related(Prefetch("sections", queryset=Section.objects.order_by("order", "id")))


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
