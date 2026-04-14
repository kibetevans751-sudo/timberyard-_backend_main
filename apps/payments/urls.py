"""
Payments URL Configuration
"""
from django.urls import path
from .views import (
    InitiatePaymentView,
    PaymentCallbackView,
    PaymentStatusView
)

app_name = 'payments'

urlpatterns = [
    path('initiate/', InitiatePaymentView.as_view(), name='initiate_payment'),
    path('callback/', PaymentCallbackView.as_view(), name='payment_callback'),
    path('status/<int:order_id>/', PaymentStatusView.as_view(), name='payment_status'),
]
