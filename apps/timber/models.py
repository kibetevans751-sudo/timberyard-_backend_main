"""
Timber Models
Defines timber products, categories, images, and reviews
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.users.models import User


class TimberCategory(models.Model):
    """
    Timber category/type model
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.ImageField(upload_to='categories/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'timber_categories'
        verbose_name_plural = 'Timber Categories'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Timber(models.Model):
    """
    Main Timber product model
    """
    STATUS_CHOICES = (
        ('available', 'Available'),
        ('sold', 'Sold'),
        ('pending', 'Pending'),
        ('inactive', 'Inactive'),
    )
    
    UNIT_CHOICES = (
        ('pieces', 'Pieces'),
        ('cubic_meters', 'Cubic Meters'),
        ('board_feet', 'Board Feet'),
        ('tons', 'Tons'),
    )
    
    # Seller Information
    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='timber_listings'
    )
    
    # Product Details
    title = models.CharField(max_length=200)
    category = models.ForeignKey(
        TimberCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name='timber_products'
    )
    description = models.TextField()
    
    # Specifications
    wood_type = models.CharField(max_length=100)  # e.g., Pine, Cedar, Mahogany
    length = models.DecimalField(max_digits=10, decimal_places=2, help_text="Length in meters")
    width = models.DecimalField(max_digits=10, decimal_places=2, help_text="Width in meters")
    thickness = models.DecimalField(max_digits=10, decimal_places=2, help_text="Thickness in meters")
    
    # Quantity & Pricing
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, default='pieces')
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Quality & Condition
    quality_grade = models.CharField(max_length=50, blank=True)  # A, B, C grade
    moisture_content = models.CharField(max_length=50, blank=True)
    treatment = models.CharField(max_length=100, blank=True)  # Treated, Untreated, etc.
    
    # Location
    location = models.CharField(max_length=200)
    county = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Status & Visibility
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    is_featured = models.BooleanField(default=False)
    is_negotiable = models.BooleanField(default=True)
    
    # Statistics
    views_count = models.IntegerField(default=0)
    favorites_count = models.IntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'timber_products'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['seller']),
            models.Index(fields=['category']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.seller.username}"
    
    def save(self, *args, **kwargs):
        # Auto-calculate total price
        self.total_price = self.price_per_unit * self.quantity
        super().save(*args, **kwargs)


class TimberImage(models.Model):
    """
    Timber product images
    """
    timber = models.ForeignKey(
        Timber,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(upload_to='timber_images/')
    is_primary = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'timber_images'
        ordering = ['order', 'uploaded_at']
    
    def __str__(self):
        return f"Image for {self.timber.title}"


class TimberReview(models.Model):
    """
    Reviews and ratings for timber products
    """
    timber = models.ForeignKey(
        Timber,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    buyer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='timber_reviews'
    )
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'timber_reviews'
        unique_together = ['timber', 'buyer']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Review by {self.buyer.username} - {self.rating} stars"


class Favorite(models.Model):
    """
    User favorites/wishlist
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='favorites'
    )
    timber = models.ForeignKey(
        Timber,
        on_delete=models.CASCADE,
        related_name='favorited_by'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'favorites'
        unique_together = ['user', 'timber']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.timber.title}"
