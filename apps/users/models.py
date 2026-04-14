"""
User Models for Timber Yard Marketplace
Defines custom user model with seller/buyer roles
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class User(AbstractUser):
    """
    Custom User Model extending Django's AbstractUser
    """
    USER_TYPE_CHOICES = (
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
        ('both', 'Both'),
    )
    
    # Basic Information
    email = models.EmailField(unique=True, db_index=True)
    phone_regex = RegexValidator(
        regex=r'^\+?254\d{9}$',
        message="Phone number must be in format: '+254712345678'"
    )
    phone_number = models.CharField(
        validators=[phone_regex],
        max_length=13,
        unique=True,
        db_index=True
    )
    
    # User Type & Role
    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES,
        default='buyer'
    )
    
    # Profile Information
    profile_picture = models.ImageField(
        upload_to='profiles/',
        null=True,
        blank=True
    )
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=200, blank=True)
    
    # Business Information (for sellers)
    business_name = models.CharField(max_length=200, blank=True)
    business_registration = models.CharField(max_length=100, blank=True)
    
    # Verification & Status
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    # Firebase Integration
    firebase_uid = models.CharField(max_length=255, null=True, blank=True, unique=True)
    fcm_token = models.CharField(max_length=255, blank=True)  # For push notifications
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'phone_number', 'user_type']
    
    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['phone_number']),
            models.Index(fields=['user_type']),
        ]
    
    def __str__(self):
        return f"{self.email} ({self.get_user_type_display()})"
    
    def save(self, *args, **kwargs):
        if self.firebase_uid == "":
            self.firebase_uid = None
        super().save(*args, **kwargs)
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username
    
    @property
    def is_seller(self):
        return self.user_type in ['seller', 'both']
    
    @property
    def is_buyer(self):
        return self.user_type in ['buyer', 'both']


class UserProfile(models.Model):
    """
    Extended user profile with additional information
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Rating & Reviews
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0)
    total_reviews = models.IntegerField(default=0)
    
    # Statistics
    total_sales = models.IntegerField(default=0)  # For sellers
    total_purchases = models.IntegerField(default=0)  # For buyers
    total_listings = models.IntegerField(default=0)  # For sellers
    
    # Address Information
    county = models.CharField(max_length=100, blank=True)
    sub_county = models.CharField(max_length=100, blank=True)
    postal_address = models.CharField(max_length=200, blank=True)
    
    # National ID (for verification)
    national_id = models.CharField(max_length=20, blank=True)
    id_verified = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_profiles'
    
    def __str__(self):
        return f"Profile of {self.user.email}"
