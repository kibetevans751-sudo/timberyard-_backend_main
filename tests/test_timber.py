"""
Timber Tests
"""
import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from apps.users.models import User
from apps.timber.models import Timber, TimberCategory


class TimberTestCase(APITestCase):
    """
    Test timber listing endpoints
    """
    
    def setUp(self):
        """Set up test data"""
        # Create seller user
        self.seller = User.objects.create_user(
            email='seller@example.com',
            username='seller',
            password='SellerPass123!',
            phone_number='+254712345678',
            user_type='seller'
        )
        
        # Create category
        self.category = TimberCategory.objects.create(
            name='Hardwood',
            description='High quality hardwood'
        )
        
        # Create timber listing
        self.timber = Timber.objects.create(
            seller=self.seller,
            title='Premium Oak Wood',
            category=self.category,
            description='High quality oak wood',
            wood_type='Oak',
            length=2.5,
            width=0.3,
            thickness=0.05,
            quantity=100,
            unit='pieces',
            price_per_unit=500,
            location='Baraton Center'
        )
    
    def test_list_timber(self):
        """Test listing all timber products"""
        url = reverse('timber:timber_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_create_timber_authenticated(self):
        """Test creating timber as authenticated seller"""
        self.client.force_authenticate(user=self.seller)
        url = reverse('timber:timber_create')
        data = {
            'title': 'Pine Wood',
            'category': self.category.id,
            'description': 'Quality pine wood',
            'wood_type': 'Pine',
            'length': 3.0,
            'width': 0.2,
            'thickness': 0.05,
            'quantity': 50,
            'unit': 'pieces',
            'price_per_unit': 300,
            'location': 'Baraton'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_timber_detail(self):
        """Test getting timber details"""
        url = reverse('timber:timber_detail', kwargs={'pk': self.timber.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data']['title'], 'Premium Oak Wood')
