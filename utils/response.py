"""
Custom Response Utilities
Standardized API response format
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def success_response(message="Success", data=None, status_code=200):
    """
    Standard success response format
    """
    response = {
        'success': True,
        'message': message,
    }
    if data is not None:
        response['data'] = data
    
    return response


def error_response(message="Error", errors=None, status_code=400):
    """
    Standard error response format
    """
    response = {
        'success': False,
        'message': message,
    }
    if errors:
        response['errors'] = errors
    
    return response


def paginated_response(message="Success", data=None, pagination=None):
    """
    Standard paginated response format
    """
    response = {
        'success': True,
        'message': message,
        'data': data,
    }
    if pagination:
        response['pagination'] = pagination
    
    return response


def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF
    """
    response = exception_handler(exc, context)
    
    if response is not None:
        custom_response_data = {
            'success': False,
            'message': 'An error occurred',
            'errors': response.data
        }
        response.data = custom_response_data
    
    return response
