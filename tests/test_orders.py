"""
Orders Tests
"""
import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from apps.users.models import User
from apps.timber.models import Timber, TimberCategory
from apps.orders.models import Order


class OrderTestCase(APITestCase):
    """
    Test order endpoints
    """
    
    def setUp(self):
        """Set up test data"""
        # Create users
        self.seller = User.objects.create_user(
            email='seller@example.com',
            username='seller',
            password='SellerPass123!',
            phone_number='+254712345678',
            user_type='seller'
        )
        
        self.buyer = User.objects.create_user(
            email='buyer@example.com',
            username='buyer',
            password='BuyerPass123!',
            phone_number='+254712345679',
            user_type='buyer'
        )
        
        # Create category and timber
        self.category = TimberCategory.objects.create(
            name='Softwood',
            description='Quality softwood'
        )
        
        self.timber = Timber.objects.create(
            seller=self.seller,
            title='Cedar Wood',
            category=self.category,
            description='Quality cedar',
            wood_type='Cedar',
            length=2.0,
            width=0.25,
            thickness=0.05,
            quantity=50,
            unit='pieces',
            price_per_unit=400,
            location='Baraton Center'
        )
    
    def test_create_order(self):
        """Test creating an order"""
        self.client.force_authenticate(user=self.buyer)
        url = reverse('orders:order_create')
        data = {
            'timber': self.timber.id,
            'quantity': 10,
            'delivery_address': '123 Main St',
            'delivery_county': 'Nandi',
            'delivery_phone': '+254712345679'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Order.objects.filter(buyer=self.buyer).exists())
    
    def test_list_orders(self):
        """Test listing user orders"""
        # Create order
        Order.objects.create(
            buyer=self.buyer,
            seller=self.seller,
            timber=self.timber,
            quantity=5,
            unit_price=400,
            total_amount=2000,
            delivery_address='123 Main St',
            delivery_county='Nandi',
            delivery_phone='+254712345679'
        )
        
        self.client.force_authenticate(user=self.buyer)
        url = reverse('orders:order_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
