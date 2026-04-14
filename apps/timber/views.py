"""
Timber Views
"""
from rest_framework import generics, permissions, status, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q, Avg
from django_filters.rest_framework import DjangoFilterBackend

from .models import Timber, TimberCategory, TimberReview, Favorite
from .serializers import (
    TimberListSerializer,
    TimberDetailSerializer,
    TimberCreateUpdateSerializer,
    TimberCategorySerializer,
    TimberReviewSerializer,
    FavoriteSerializer
)
from apps.authentication.permissions import IsSeller, IsOwner
from utils.response import success_response, error_response


class TimberCategoryListView(generics.ListAPIView):
    """
    GET /api/timber/categories/
    """
    queryset = TimberCategory.objects.filter(is_active=True)
    serializer_class = TimberCategorySerializer
    permission_classes = [permissions.AllowAny]


class TimberListView(generics.ListAPIView):
    """
    GET /api/timber/
    List all available timber products with search and filters
    """
    serializer_class = TimberListSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'wood_type', 'status', 'seller', 'county']
    search_fields = ['title', 'description', 'wood_type', 'location']
    ordering_fields = ['created_at', 'price_per_unit', 'views_count']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = Timber.objects.filter(status='available')
        
        # Price range filter
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        
        if min_price:
            queryset = queryset.filter(price_per_unit__gte=min_price)
        if max_price:
            queryset = queryset.filter(price_per_unit__lte=max_price)
        
        return queryset


class TimberCreateView(generics.CreateAPIView):
    """
    POST /api/timber/
    Create new timber listing (sellers only)
    """
    serializer_class = TimberCreateUpdateSerializer
    permission_classes = [permissions.IsAuthenticated, IsSeller]
    
    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            timber = serializer.save(seller=request.user)
            return Response(
                success_response(
                    message="Timber listing created successfully",
                    data=TimberDetailSerializer(timber, context={'request': request}).data
                ),
                status=status.HTTP_201_CREATED
            )
        return Response(
            error_response(message="Failed to create listing", errors=serializer.errors),
            status=status.HTTP_400_BAD_REQUEST
        )


class TimberDetailView(generics.RetrieveAPIView):
    """
    GET /api/timber/<id>/
    Get timber product details
    """
    queryset = Timber.objects.all()
    serializer_class = TimberDetailSerializer
    permission_classes = [permissions.AllowAny]
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Increment view count
        instance.views_count += 1
        instance.save(update_fields=['views_count'])
        
        serializer = self.get_serializer(instance)
        return Response(
            success_response(
                message="Timber details retrieved",
                data=serializer.data
            )
        )


class TimberUpdateView(generics.UpdateAPIView):
    """
    PUT/PATCH /api/timber/<id>/
    Update timber listing (owner only)
    """
    queryset = Timber.objects.all()
    serializer_class = TimberCreateUpdateSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        
        if serializer.is_valid():
            timber = serializer.save()
            return Response(
                success_response(
                    message="Timber listing updated successfully",
                    data=TimberDetailSerializer(timber, context={'request': request}).data
                )
            )
        return Response(
            error_response(message="Update failed", errors=serializer.errors),
            status=status.HTTP_400_BAD_REQUEST
        )


class TimberDeleteView(generics.DestroyAPIView):
    """
    DELETE /api/timber/<id>/
    Delete timber listing (owner only)
    """
    queryset = Timber.objects.all()
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return Response(
            success_response(message="Timber listing deleted successfully"),
            status=status.HTTP_204_NO_CONTENT
        )


class MyListingsView(generics.ListAPIView):
    """
    GET /api/timber/my-listings/
    Get current user's timber listings
    """
    serializer_class = TimberListSerializer
    permission_classes = [permissions.IsAuthenticated, IsSeller]
    
    def get_queryset(self):
        return Timber.objects.filter(seller=self.request.user)


class TimberReviewCreateView(generics.CreateAPIView):
    """
    POST /api/timber/<timber_id>/reviews/
    Create review for timber product
    """
    serializer_class = TimberReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, timber_id):
        try:
            timber = Timber.objects.get(id=timber_id)
        except Timber.DoesNotExist:
            return Response(
                error_response(message="Timber not found"),
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save(timber=timber, buyer=request.user)
            return Response(
                success_response(
                    message="Review submitted successfully",
                    data=serializer.data
                ),
                status=status.HTTP_201_CREATED
            )
        return Response(
            error_response(message="Review submission failed", errors=serializer.errors),
            status=status.HTTP_400_BAD_REQUEST
        )


class FavoriteToggleView(APIView):
    """
    POST /api/timber/<timber_id>/favorite/
    Toggle favorite status
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, timber_id):
        try:
            timber = Timber.objects.get(id=timber_id)
        except Timber.DoesNotExist:
            return Response(
                error_response(message="Timber not found"),
                status=status.HTTP_404_NOT_FOUND
            )
        
        favorite, created = Favorite.objects.get_or_create(
            user=request.user,
            timber=timber
        )
        
        if not created:
            favorite.delete()
            timber.favorites_count -= 1
            timber.save(update_fields=['favorites_count'])
            return Response(
                success_response(message="Removed from favorites", data={'favorited': False})
            )
        else:
            timber.favorites_count += 1
            timber.save(update_fields=['favorites_count'])
            return Response(
                success_response(message="Added to favorites", data={'favorited': True})
            )


class MyFavoritesView(generics.ListAPIView):
    """
    GET /api/timber/favorites/
    Get user's favorite timber products
    """
    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)
