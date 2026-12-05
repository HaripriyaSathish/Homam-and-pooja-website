"""Safety net: ask Razorpay about recent unpaid bookings and confirm any that were actually paid.

    python manage.py check_payments            (last 3 days)
    python manage.py check_payments --days 7

Run it every 15–30 minutes from the server's scheduler (cron / Task Scheduler) in case a webhook is missed.
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from bookings.models import Booking
from bookings.views import sync_with_razorpay


class Command(BaseCommand):
    help = "Confirm bookings that were paid on Razorpay but are still pending / failed here."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=3)

    def handle(self, *args, days, **opts):
        since = timezone.now() - timedelta(days=days)
        qs = Booking.objects.filter(created_at__gte=since, payment_status__in=["pending", "failed"]).exclude(razorpay_order_id="")
        found = sum(1 for b in qs if sync_with_razorpay(b))
        self.stdout.write(f"Checked {qs.count() + found} booking(s); confirmed {found} paid.")
