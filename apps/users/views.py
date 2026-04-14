"""
User Views
"""
from rest_framework import generics, permissions
from rest_framework.response import Response
from .models import User
from .serializers import UserListSerializer, UserDetailSerializer
from utils.response import success_response


class UserListView(generics.ListAPIView):
    """
    API endpoint to list users
    GET /api/users/
    """
    queryset = User.objects.filter(is_active=True)
    serializer_class = UserListSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ['username', 'first_name', 'last_name', 'location']
    filterset_fields = ['user_type', 'is_verified']
    
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(
            success_response(
                message="Users retrieved successfully",
                data=serializer.data
            )
        )


class UserDetailView(generics.RetrieveAPIView):
    """
    API endpoint to get user details
    GET /api/users/<id>/
    """
    queryset = User.objects.filter(is_active=True)
    serializer_class = UserDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(
            success_response(
                message="User details retrieved",
                data=serializer.data
            )
        )
