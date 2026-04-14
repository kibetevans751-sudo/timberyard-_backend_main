"""
Timber Services
Business logic for timber operations
"""
from django.db.models import Count, Avg, Q
from .models import Timber, TimberCategory


class TimberService:
    """
    Service class for timber business logic
    """
    
    @staticmethod
    def get_featured_timber(limit=10):
        """
        Get featured timber products
        """
        return Timber.objects.filter(
            status='available',
            is_featured=True
        ).order_by('-created_at')[:limit]
    
    @staticmethod
    def get_popular_timber(limit=10):
        """
        Get popular timber based on views and favorites
        """
        return Timber.objects.filter(
            status='available'
        ).order_by('-views_count', '-favorites_count')[:limit]
    
    @staticmethod
    def search_timber(query):
        """
        Search timber products
        """
        return Timber.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(wood_type__icontains=query) |
            Q(location__icontains=query),
            status='available'
        )
    
    @staticmethod
    def get_similar_timber(timber, limit=5):
        """
        Get similar timber products
        """
        return Timber.objects.filter(
            category=timber.category,
            status='available'
        ).exclude(id=timber.id).order_by('-created_at')[:limit]
    
    @staticmethod
    def get_seller_statistics(seller):
        """
        Get seller's timber statistics
        """
        timber_queryset = Timber.objects.filter(seller=seller)
        
        return {
            'total_listings': timber_queryset.count(),
            'active_listings': timber_queryset.filter(status='available').count(),
            'sold_listings': timber_queryset.filter(status='sold').count(),
            'total_views': timber_queryset.aggregate(total=Count('views_count'))['total'] or 0,
            'average_price': timber_queryset.aggregate(avg=Avg('price_per_unit'))['avg'] or 0,
        }
    
    @staticmethod
    def update_timber_status(timber_id, new_status):
        """
        Update timber status
        """
        try:
            timber = Timber.objects.get(id=timber_id)
            timber.status = new_status
            timber.save()
            return True, timber
        except Timber.DoesNotExist:
            return False, None
