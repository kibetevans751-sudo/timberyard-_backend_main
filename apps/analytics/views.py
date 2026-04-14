"""
Analytics Views
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import timedelta

from apps.timber.models import Timber
from apps.orders.models import Order
from apps.users.models import User
from utils.response import success_response


class DashboardStatsView(APIView):
    """
    GET /api/analytics/dashboard/
    Get dashboard statistics for current user
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        if user.is_seller:
            stats = self.get_seller_stats(user)
        else:
            stats = self.get_buyer_stats(user)
        
        return Response(
            success_response(
                message="Dashboard stats retrieved",
                data=stats
            )
        )
    
    def get_seller_stats(self, user):
        """Get statistics for seller"""
        timber_listings = Timber.objects.filter(seller=user)
        orders = Order.objects.filter(seller=user)
        
        # Last 30 days
        last_30_days = timezone.now() - timedelta(days=30)
        recent_orders = orders.filter(created_at__gte=last_30_days)
        
        return {
            'total_listings': timber_listings.count(),
            'active_listings': timber_listings.filter(status='available').count(),
            'sold_listings': timber_listings.filter(status='sold').count(),
            'total_orders': orders.count(),
            'pending_orders': orders.filter(status='pending').count(),
            'completed_orders': orders.filter(status='delivered').count(),
            'total_revenue': orders.filter(
                payment_status='completed'
            ).aggregate(total=Sum('total_amount'))['total'] or 0,
            'recent_orders_count': recent_orders.count(),
            'total_views': timber_listings.aggregate(total=Sum('views_count'))['total'] or 0,
        }
    
    def get_buyer_stats(self, user):
        """Get statistics for buyer"""
        orders = Order.objects.filter(buyer=user)
        favorites = user.favorites.count()
        
        return {
            'total_orders': orders.count(),
            'pending_orders': orders.filter(status__in=['pending', 'confirmed']).count(),
            'completed_orders': orders.filter(status='delivered').count(),
            'cancelled_orders': orders.filter(status='cancelled').count(),
            'total_spent': orders.filter(
                payment_status='completed'
            ).aggregate(total=Sum('total_amount'))['total'] or 0,
            'favorites_count': favorites,
        }


class MarketInsightsView(APIView):
    """
    GET /api/analytics/market-insights/
    Get market insights and price trends
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        # Get average prices by wood type
        wood_types_stats = Timber.objects.filter(
            status='available'
        ).values('wood_type').annotate(
            avg_price=Avg('price_per_unit'),
            count=Count('id'),
            total_quantity=Sum('quantity')
        ).order_by('-count')[:10]
        
        # Get popular categories
        popular_categories = Timber.objects.filter(
            status='available'
        ).values('category__name').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        # Get active sellers count
        active_sellers = User.objects.filter(
            user_type__in=['seller', 'both'],
            timber_listings__status='available'
        ).distinct().count()
        
        return Response(
            success_response(
                message="Market insights retrieved",
                data={
                    'wood_types': list(wood_types_stats),
                    'popular_categories': list(popular_categories),
                    'active_sellers': active_sellers,
                    'total_listings': Timber.objects.filter(status='available').count(),
                }
            )
        )
