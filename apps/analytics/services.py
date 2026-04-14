"""
Analytics Services
Business intelligence and reporting
"""
from django.db.models import Count, Sum, Avg, Min, Max
from django.utils import timezone
from datetime import timedelta

from apps.timber.models import Timber
from apps.orders.models import Order
from apps.users.models import User


class AnalyticsService:
    """
    Service for analytics and reporting
    """
    
    @staticmethod
    def get_platform_stats():
        """
        Get overall platform statistics
        """
        return {
            'total_users': User.objects.count(),
            'total_sellers': User.objects.filter(user_type__in=['seller', 'both']).count(),
            'total_buyers': User.objects.filter(user_type__in=['buyer', 'both']).count(),
            'total_listings': Timber.objects.count(),
            'active_listings': Timber.objects.filter(status='available').count(),
            'total_orders': Order.objects.count(),
            'completed_orders': Order.objects.filter(status='delivered').count(),
            'total_revenue': Order.objects.filter(
                payment_status='completed'
            ).aggregate(total=Sum('total_amount'))['total'] or 0,
        }
    
    @staticmethod
    def get_trending_timber():
        """
        Get trending timber based on views and favorites
        """
        last_7_days = timezone.now() - timedelta(days=7)
        
        return Timber.objects.filter(
            status='available',
            created_at__gte=last_7_days
        ).order_by('-views_count', '-favorites_count')[:10]
    
    @staticmethod
    def get_sales_report(seller, start_date=None, end_date=None):
        """
        Generate sales report for a seller
        """
        orders = Order.objects.filter(seller=seller)
        
        if start_date:
            orders = orders.filter(created_at__gte=start_date)
        if end_date:
            orders = orders.filter(created_at__lte=end_date)
        
        return {
            'total_sales': orders.count(),
            'completed_sales': orders.filter(status='delivered').count(),
            'pending_sales': orders.filter(status__in=['pending', 'confirmed']).count(),
            'cancelled_sales': orders.filter(status='cancelled').count(),
            'total_revenue': orders.filter(
                payment_status='completed'
            ).aggregate(total=Sum('total_amount'))['total'] or 0,
            'average_order_value': orders.aggregate(avg=Avg('total_amount'))['avg'] or 0,
        }
    
    @staticmethod
    def get_price_trends(wood_type=None, days=30):
        """
        Get price trends for timber
        """
        start_date = timezone.now() - timedelta(days=days)
        
        queryset = Timber.objects.filter(
            created_at__gte=start_date,
            status='available'
        )
        
        if wood_type:
            queryset = queryset.filter(wood_type=wood_type)
        
        return queryset.values('wood_type').annotate(
            avg_price=Avg('price_per_unit'),
            min_price=Min('price_per_unit'),
            max_price=Max('price_per_unit'),
            count=Count('id')
        ).order_by('wood_type')
