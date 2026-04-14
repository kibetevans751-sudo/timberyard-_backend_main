"""
Payment Serializers
"""
from rest_framework import serializers
from django.core.validators import RegexValidator


class STKPushSerializer(serializers.Serializer):
    """
    Serializer for initiating STK Push
    """
    order_id = serializers.IntegerField(required=True)
    phone_regex = RegexValidator(
        regex=r'^254\d{9}$',
        message="Phone number must be in format: '254712345678'"
    )
    phone_number = serializers.CharField(
        validators=[phone_regex],
        required=True
    )


class PaymentCallbackSerializer(serializers.Serializer):
    """
    Serializer for M-PESA callback data
    """
    Body = serializers.DictField()
