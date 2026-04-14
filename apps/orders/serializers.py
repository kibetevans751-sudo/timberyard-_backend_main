"""
Orders Serializers
"""
from rest_framework import serializers
from .models import Order, OrderStatusHistory
from apps.timber.serializers import TimberListSerializer
from apps.users.serializers import UserListSerializer


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    changed_by = UserListSerializer(read_only=True)
    
    class Meta:
        model = OrderStatusHistory
        fields = ['id', 'status', 'note', 'changed_by', 'created_at']


class OrderListSerializer(serializers.ModelSerializer):
    buyer = UserListSerializer(read_only=True)
    seller = UserListSerializer(read_only=True)
    timber = TimberListSerializer(read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'buyer', 'seller', 'timber',
            'quantity', 'unit_price', 'total_amount',
            'status', 'payment_status', 'created_at'
        ]


class OrderDetailSerializer(serializers.ModelSerializer):
    buyer = UserListSerializer(read_only=True)
    seller = UserListSerializer(read_only=True)
    timber = TimberListSerializer(read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'buyer', 'seller', 'timber',
            'quantity', 'unit_price', 'total_amount',
            'delivery_address', 'delivery_county', 'delivery_phone',
            'delivery_notes', 'status', 'payment_status',
            'payment_method', 'transaction_id',
            'status_history', 'created_at', 'updated_at',
            'confirmed_at', 'delivered_at'
        ]


class OrderCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = [
            'timber', 'quantity', 'delivery_address',
            'delivery_county', 'delivery_phone', 'delivery_notes'
        ]
    
    def validate(self, attrs):
        timber = attrs.get('timber')
        quantity = attrs.get('quantity')
        
        if timber.quantity < quantity:
            raise serializers.ValidationError(
                {"quantity": "Requested quantity exceeds available stock"}
            )
        
        if timber.status != 'available':
            raise serializers.ValidationError(
                {"timber": "This timber is no longer available"}
            )
        
        return attrs
    
    def create(self, validated_data):
        timber = validated_data['timber']
        quantity = validated_data['quantity']
        
        order = Order.objects.create(
            **validated_data,
            seller=timber.seller,
            unit_price=timber.price_per_unit,
            total_amount=timber.price_per_unit * quantity
        )
        
        # Create initial status history
        OrderStatusHistory.objects.create(
            order=order,
            status='pending',
            note='Order created',
            changed_by=order.buyer
        )
        
        return order


class OrderStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.STATUS_CHOICES)
    note = serializers.CharField(required=False, allow_blank=True)
