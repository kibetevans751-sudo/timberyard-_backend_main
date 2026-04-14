"""
Orders Views
"""
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone
from django.db import models

from .models import Order, OrderStatusHistory
from .serializers import (
    OrderListSerializer,
    OrderDetailSerializer,
    OrderCreateSerializer,
    OrderStatusUpdateSerializer
)
from utils.response import success_response, error_response


class OrderCreateView(generics.CreateAPIView):
    """
    POST /api/orders/
    Create new order
    """
    serializer_class = OrderCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            order = serializer.save(buyer=request.user)
            return Response(
                success_response(
                    message="Order created successfully",
                    data=OrderDetailSerializer(order).data
                ),
                status=status.HTTP_201_CREATED
            )
        return Response(
            error_response(message="Order creation failed", errors=serializer.errors),
            status=status.HTTP_400_BAD_REQUEST
        )


class OrderListView(generics.ListAPIView):
    """
    GET /api/orders/
    List user's orders (buyer or seller)
    """
    serializer_class = OrderListSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        role = self.request.query_params.get('role', 'buyer').lower().strip()
        
        if role == 'seller':
            return Order.objects.filter(seller=user)
        return Order.objects.filter(buyer=user)


class OrderDetailView(generics.RetrieveAPIView):
    """
    GET /api/orders/<id>/
    Get order details
    """
    serializer_class = OrderDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return Order.objects.filter(
            models.Q(buyer=user) | models.Q(seller=user)
        )


class OrderStatusUpdateView(APIView):
    """
    PATCH /api/orders/<id>/status/
    Update order status (seller only)
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def patch(self, request, pk):
        try:
            # Allow both buyer and seller to update status, but with different permissions
            order = Order.objects.get(
                models.Q(id=pk) & (models.Q(seller=request.user) | models.Q(buyer=request.user))
            )
        except Order.DoesNotExist:
            return Response(
                error_response(message="Order not found"),
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = OrderStatusUpdateSerializer(data=request.data)
        if serializer.is_valid():
            new_status = serializer.validated_data['status']
            note = serializer.validated_data.get('note', '')
            
            # Permission check: Buyer can only mark as 'delivered'
            if order.buyer == request.user and new_status != 'delivered':
                return Response(
                    error_response(message="Buyers can only mark orders as delivered"),
                    status=status.HTTP_403_FORBIDDEN
                )
            
            order.status = new_status
            
            if new_status == 'confirmed':
                order.confirmed_at = timezone.now()
            elif new_status == 'delivered':
                order.delivered_at = timezone.now()
            
            order.save()
            
            # Create status history
            OrderStatusHistory.objects.create(
                order=order,
                status=new_status,
                note=note,
                changed_by=request.user
            )
            
            return Response(
                success_response(
                    message="Order status updated",
                    data=OrderDetailSerializer(order).data
                )
            )
        
        return Response(
            error_response(message="Status update failed", errors=serializer.errors),
            status=status.HTTP_400_BAD_REQUEST
        )


class OrderCancelView(APIView):
    """
    POST /api/orders/<id>/cancel/
    Cancel order (buyer only)
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        try:
            order = Order.objects.get(id=pk, buyer=request.user)
        except Order.DoesNotExist:
            return Response(
                error_response(message="Order not found"),
                status=status.HTTP_404_NOT_FOUND
            )
        
        if order.status not in ['pending', 'confirmed']:
            return Response(
                error_response(message="Order cannot be cancelled at this stage"),
                status=status.HTTP_400_BAD_REQUEST
            )
        
        order.status = 'cancelled'
        order.save()
        
        OrderStatusHistory.objects.create(
            order=order,
            status='cancelled',
            note='Cancelled by buyer',
            changed_by=request.user
        )
        
        return Response(
            success_response(message="Order cancelled successfully")
        )
