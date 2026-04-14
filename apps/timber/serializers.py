"""
Timber Serializers
"""
from rest_framework import serializers
from .models import Timber, TimberCategory, TimberImage, TimberReview, Favorite
from apps.users.serializers import UserListSerializer


class TimberCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TimberCategory
        fields = ['id', 'name', 'description', 'icon']


class TimberImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimberImage
        fields = ['id', 'image', 'is_primary', 'order', 'uploaded_at']
        read_only_fields = ['uploaded_at']


class TimberReviewSerializer(serializers.ModelSerializer):
    buyer = UserListSerializer(read_only=True)
    
    class Meta:
        model = TimberReview
        fields = ['id', 'buyer', 'rating', 'comment', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class TimberListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing timber products (minimal data)
    """
    seller = UserListSerializer(read_only=True)
    category = TimberCategorySerializer(read_only=True)
    primary_image = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()
    
    class Meta:
        model = Timber
        fields = [
            'id', 'title', 'seller', 'category', 'wood_type',
            'length', 'width', 'thickness',
            'quantity', 'unit', 'price_per_unit', 'total_price',
            'location', 'status', 'is_featured', 'is_negotiable',
            'primary_image', 'average_rating', 'views_count',
            'created_at'
        ]
    
    def get_primary_image(self, obj):
        primary = obj.images.filter(is_primary=True).first()
        if primary:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(primary.image.url)
        return None
    
    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if reviews:
            return round(sum(r.rating for r in reviews) / len(reviews), 2)
        return 0


class TimberDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for detailed timber product view
    """
    seller = UserListSerializer(read_only=True)
    category = TimberCategorySerializer(read_only=True)
    images = TimberImageSerializer(many=True, read_only=True)
    reviews = TimberReviewSerializer(many=True, read_only=True)
    average_rating = serializers.SerializerMethodField()
    total_reviews = serializers.SerializerMethodField()
    is_favorited = serializers.SerializerMethodField()
    
    class Meta:
        model = Timber
        fields = [
            'id', 'seller', 'title', 'category', 'description',
            'wood_type', 'length', 'width', 'thickness',
            'quantity', 'unit', 'price_per_unit', 'total_price',
            'quality_grade', 'moisture_content', 'treatment',
            'location', 'county', 'latitude', 'longitude',
            'status', 'is_featured', 'is_negotiable',
            'views_count', 'favorites_count',
            'images', 'reviews', 'average_rating', 'total_reviews',
            'is_favorited', 'created_at', 'updated_at'
        ]
    
    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if reviews:
            return round(sum(r.rating for r in reviews) / len(reviews), 2)
        return 0
    
    def get_total_reviews(self, obj):
        return obj.reviews.count()
    
    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Favorite.objects.filter(user=request.user, timber=obj).exists()
        return False


class TimberCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating/updating timber products
    """
    images = TimberImageSerializer(many=True, read_only=True)
    uploaded_images = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = Timber
        fields = [
            'id', 'title', 'category', 'description',
            'wood_type', 'length', 'width', 'thickness',
            'quantity', 'unit', 'price_per_unit',
            'quality_grade', 'moisture_content', 'treatment',
            'location', 'county', 'latitude', 'longitude',
            'is_negotiable', 'images', 'uploaded_images'
        ]
    
    def create(self, validated_data):
        uploaded_images = validated_data.pop('uploaded_images', [])
        timber = Timber.objects.create(**validated_data)
        
        # Handle image uploads
        for idx, image in enumerate(uploaded_images):
            TimberImage.objects.create(
                timber=timber,
                image=image,
                is_primary=(idx == 0),
                order=idx
            )
        
        return timber
    
    def update(self, instance, validated_data):
        uploaded_images = validated_data.pop('uploaded_images', [])
        
        # Update timber fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Add new images if provided
        if uploaded_images:
            existing_count = instance.images.count()
            for idx, image in enumerate(uploaded_images):
                TimberImage.objects.create(
                    timber=instance,
                    image=image,
                    order=existing_count + idx
                )
        
        return instance


class FavoriteSerializer(serializers.ModelSerializer):
    timber = TimberListSerializer(read_only=True)
    
    class Meta:
        model = Favorite
        fields = ['id', 'timber', 'created_at']
