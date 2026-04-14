"""
Payments Views
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .mpesa import MpesaService
from .serializers import STKPushSerializer, PaymentCallbackSerializer
from apps.orders.models import Order
from utils.response import success_response, error_response
from utils.logger import log_info, log_error


class InitiatePaymentView(APIView):
    """
    POST /api/payments/initiate/
    Initiate M-PESA STK Push
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = STKPushSerializer(data=request.data)
        
        if serializer.is_valid():
            order_id = serializer.validated_data['order_id']
            phone_number = serializer.validated_data['phone_number']
            
            try:
                order = Order.objects.get(id=order_id, buyer=request.user)
            except Order.DoesNotExist:
                return Response(
                    error_response(message="Order not found"),
                    status=status.HTTP_404_NOT_FOUND
                )
            
            if order.payment_status == 'completed':
                return Response(
                    error_response(message="Order already paid"),
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Initiate M-PESA payment
            mpesa = MpesaService()
            result = mpesa.stk_push(
                phone_number=phone_number,
                amount=float(order.total_amount),
                account_reference=order.order_number,
                transaction_desc=f"Payment for Order {order.order_number}"
            )
            
            if result['success']:
                order.payment_status = 'processing'
                order.save()
                
                log_info(f"Payment initiated for order {order.order_number}")
                
                return Response(
                    success_response(
                        message="Payment initiated. Please enter your M-PESA PIN",
                        data={
                            'checkout_request_id': result['checkout_request_id'],
                            'order_number': order.order_number
                        }
                    )
                )
            else:
                return Response(
                    error_response(
                        message=result['message'],
                        errors={'mpesa': result['message']}
                    ),
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(
            error_response(message="Invalid data", errors=serializer.errors),
            status=status.HTTP_400_BAD_REQUEST
        )


@method_decorator(csrf_exempt, name='dispatch')
class PaymentCallbackView(APIView):
    """
    POST /api/payments/callback/
    M-PESA payment callback endpoint
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        try:
            callback_data = request.data
            log_info(f"M-PESA Callback received: {callback_data}")
            
            # Extract callback data
            result_code = callback_data.get('Body', {}).get('stkCallback', {}).get('ResultCode')
            checkout_request_id = callback_data.get('Body', {}).get('stkCallback', {}).get('CheckoutRequestID')
            
            if result_code == 0:
                # Payment successful
                callback_metadata = callback_data.get('Body', {}).get('stkCallback', {}).get('CallbackMetadata', {}).get('Item', [])
                
                # Extract transaction details
                mpesa_receipt = None
                phone_number = None
                
                for item in callback_metadata:
                    if item.get('Name') == 'MpesaReceiptNumber':
                        mpesa_receipt = item.get('Value')
                    elif item.get('Name') == 'PhoneNumber':
                        phone_number = item.get('Value')
                
                # Update order
                # Note: You need to store checkout_request_id with order to match
                # For now, we'll log the successful payment
                log_info(f"Payment successful. Receipt: {mpesa_receipt}")
                
                return Response({'ResultCode': 0, 'ResultDesc': 'Success'})
            else:
                # Payment failed
                log_error(f"Payment failed. Result Code: {result_code}")
                return Response({'ResultCode': 1, 'ResultDesc': 'Failed'})
        
        except Exception as e:
            log_error(f"Callback processing error: {str(e)}")
            return Response({'ResultCode': 1, 'ResultDesc': 'Error'})


class PaymentStatusView(APIView):
    """
    GET /api/payments/status/<order_id>/
    Check payment status for an order
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id, buyer=request.user)
            
            return Response(
                success_response(
                    message="Payment status retrieved",
                    data={
                        'order_number': order.order_number,
                        'payment_status': order.payment_status,
                        'total_amount': str(order.total_amount),
                        'transaction_id': order.transaction_id
                    }
                )
            )
        
        except Order.DoesNotExist:
            return Response(
                error_response(message="Order not found"),
                status=status.HTTP_404_NOT_FOUND
            )
