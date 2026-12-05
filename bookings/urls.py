from django.urls import path

from . import views

app_name = "bookings"

urlpatterns = [
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:service_id>/", views.cart_add, name="cart_add"),
    path("cart/update/", views.cart_update, name="cart_update"),
    path("cart/remove/<str:key>/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("payment/verify/", views.payment_verify, name="payment_verify"),
    path("payment/failed/", views.payment_failed_report, name="payment_failed_report"),
    path("payment/webhook/", views.payment_webhook, name="payment_webhook"),
    path("payment/<str:booking_id>/", views.payment, name="payment"),
    path("booking/success/<str:booking_id>/", views.success, name="success"),
    path("booking/failed/<str:booking_id>/", views.failed, name="failed"),
    path("booking/invoice/<str:booking_id>/", views.invoice_download, name="invoice"),
]
