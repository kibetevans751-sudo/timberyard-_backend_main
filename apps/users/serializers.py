"""
User Serializers
"""
from rest_framework import serializers
from .models import User, UserProfile


class UserListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing users (minimal information)
    """
    full_name = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = (
            'id', 'username', 'full_name', 'profile_picture',
            'user_type', 'is_verified', 'location'
        )


class UserDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for detailed user information
    """
    full_name = serializers.ReadOnlyField()
    profile = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = (
            'id', 'email', 'username', 'full_name', 'phone_number',
            'user_type', 'profile_picture', 'bio', 'location',
            'business_name', 'is_verified', 'created_at', 'profile'
        )
    
    def get_profile(self, obj):
        try:
            profile = obj.profile
            return {
                'rating': str(profile.rating),
                'total_reviews': profile.total_reviews,
                'total_sales': profile.total_sales,
                'total_purchases': profile.total_purchases,
            }
        except UserProfile.DoesNotExist:
            return None
