"""
Custom Permissions for Timber Yard
"""
from rest_framework import permissions


class IsSeller(permissions.BasePermission):
    """
    Permission to check if user is a seller
    """
    message = 'You must be a seller to perform this action.'
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_seller
        )


class IsBuyer(permissions.BasePermission):
    """
    Permission to check if user is a buyer
    """
    message = 'You must be a buyer to perform this action.'
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_buyer
        )


class IsOwner(permissions.BasePermission):
    """
    Permission to check if user is the owner of the object
    """
    message = 'You must be the owner to perform this action.'
    
    def has_object_permission(self, request, view, obj):
        # Check if object has 'user' or 'seller' attribute
        if hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'seller'):
            return obj.seller == request.user
        return False


class IsVerified(permissions.BasePermission):
    """
    Permission to check if user is verified
    """
    message = 'Your account must be verified to perform this action.'
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_verified
        )
