"""
Timber URL Configuration
"""
from django.urls import path
from .views import (
    TimberCategoryListView,
    TimberListView,
    TimberCreateView,
    TimberDetailView,
    TimberUpdateView,
    TimberDeleteView,
    MyListingsView,
    TimberReviewCreateView,
    FavoriteToggleView,
    MyFavoritesView
)

app_name = 'timber'

urlpatterns = [
    # Categories
    path('categories/', TimberCategoryListView.as_view(), name='category_list'),
    
    # Timber CRUD
    path('', TimberListView.as_view(), name='timber_list'),
    path('create/', TimberCreateView.as_view(), name='timber_create'),
    path('<int:pk>/', TimberDetailView.as_view(), name='timber_detail'),
    path('<int:pk>/update/', TimberUpdateView.as_view(), name='timber_update'),
    path('<int:pk>/delete/', TimberDeleteView.as_view(), name='timber_delete'),
    
    # My Listings
    path('my-listings/', MyListingsView.as_view(), name='my_listings'),
    
    # Reviews
    path('<int:timber_id>/reviews/', TimberReviewCreateView.as_view(), name='timber_review'),
    
    # Favorites
    path('<int:timber_id>/favorite/', FavoriteToggleView.as_view(), name='favorite_toggle'),
    path('favorites/', MyFavoritesView.as_view(), name='my_favorites'),
]
