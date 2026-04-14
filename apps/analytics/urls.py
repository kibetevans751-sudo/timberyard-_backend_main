"""
Analytics URL Configuration
"""
from django.urls import path
from .views import DashboardStatsView, MarketInsightsView

app_name = 'analytics'

urlpatterns = [
    path('dashboard/', DashboardStatsView.as_view(), name='dashboard_stats'),
    path('market-insights/', MarketInsightsView.as_view(), name='market_insights'),
]
