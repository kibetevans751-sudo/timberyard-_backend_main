"""
Authentication Tests
"""
import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from apps.users.models import User


class AuthenticationTestCase(APITestCase):
    """
    Test user authentication endpoints
    """
    
    def setUp(self):
        """Set up test data"""
        self.register_url = reverse('authentication:register')
        self.login_url = reverse('authentication:login')
        self.user_data = {
            'email': 'test@example.com',
            'username': 'testuser',
            'password': 'TestPass123!',
            'password_confirm': 'TestPass123!',
            'phone_number': '+254712345678',
            'first_name': 'Test',
            'last_name': 'User',
            'user_type': 'buyer'
        }
    
    def test_user_registration(self):
        """Test user registration"""
        response = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue('tokens' in response.data['data'])
        self.assertTrue(User.objects.filter(email='test@example.com').exists())
    
    def test_user_login(self):
        """Test user login"""
        # Create user first
        User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='TestPass123!',
            phone_number='+254712345678',
            user_type='buyer'
        )
        
        # Login
        login_data = {
            'email': 'test@example.com',
            'password': 'TestPass123!'
        }
        response = self.client.post(self.login_url, login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue('tokens' in response.data['data'])
    
    def test_invalid_login(self):
        """Test login with invalid credentials"""
        login_data = {
            'email': 'wrong@example.com',
            'password': 'WrongPass123!'
        }
        response = self.client.post(self.login_url, login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
