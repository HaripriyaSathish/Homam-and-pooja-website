from django.db import migrations, models


class Migration(migrations.Migration):
    """Payments moved from Razorpay to Cashfree: keep the stored ids, just rename the columns."""

    dependencies = [("bookings", "0003_chosen_location")]

    operations = [
        migrations.RenameField("booking", "razorpay_order_id", "cashfree_order_id"),
        migrations.RenameField("booking", "razorpay_payment_id", "cashfree_payment_id"),
        migrations.RemoveField("booking", "razorpay_signature"),
        migrations.AlterField("booking", "cashfree_order_id",
                              models.CharField("Cashfree order ID", max_length=100, blank=True)),
        migrations.AlterField("booking", "cashfree_payment_id",
                              models.CharField("Cashfree payment ID", max_length=100, blank=True)),
    ]
