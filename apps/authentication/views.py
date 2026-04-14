"""
Authentication Views
Handles user registration, login, logout, and profile management
"""
from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordResetForm

from apps.users.models import User
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserProfileSerializer,
    ChangePasswordSerializer
)
from utils.response import success_response, error_response


class UserRegistrationView(generics.CreateAPIView):
    """
    API endpoint for user registration
    POST /api/auth/register/
    """
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response(
                success_response(
                    message="Registration successful",
                    data={
                        'user': UserProfileSerializer(user).data,
                        'tokens': {
                            'refresh': str(refresh),
                            'access': str(refresh.access_token),
                        }
                    }
                ),
                status=status.HTTP_201_CREATED
            )
        
        return Response(
            error_response(
                message="Registration failed",
                errors=serializer.errors
            ),
            status=status.HTTP_400_BAD_REQUEST
        )


class UserLoginView(APIView):
    """
    API endpoint for user login
    POST /api/auth/login/
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = UserLoginSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Update last login
            from django.utils import timezone
            user.last_login = timezone.now()
            user.save(update_fields=['last_login'])
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response(
                success_response(
                    message="Login successful",
                    data={
                        'user': UserProfileSerializer(user).data,
                        'tokens': {
                            'refresh': str(refresh),
                            'access': str(refresh.access_token),
                        }
                    }
                ),
                status=status.HTTP_200_OK
            )
        
        return Response(
            error_response(
                message="Login failed",
                errors=serializer.errors
            ),
            status=status.HTTP_400_BAD_REQUEST
        )


class UserLogoutView(APIView):
    """
    API endpoint for user logout
    POST /api/auth/logout/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            return Response(
                success_response(message="Logout successful"),
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                error_response(
                    message="Logout failed",
                    errors={'detail': str(e)}
                ),
                status=status.HTTP_400_BAD_REQUEST
            )


class CurrentUserView(generics.RetrieveUpdateAPIView):
    """
    API endpoint to get/update current user profile
    GET/PUT/PATCH /api/auth/me/
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(
            success_response(
                message="User profile retrieved",
                data=serializer.data
            )
        )
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        
        if serializer.is_valid():
            self.perform_update(serializer)
            return Response(
                success_response(
                    message="Profile updated successfully",
                    data=serializer.data
                )
            )
        
        return Response(
            error_response(
                message="Profile update failed",
                errors=serializer.errors
            ),
            status=status.HTTP_400_BAD_REQUEST
        )


class ChangePasswordView(APIView):
    """
    API endpoint for changing password
    POST /api/auth/change-password/
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            # Update session to prevent logout
            update_session_auth_hash(request, user)
            
            return Response(
                success_response(message="Password changed successfully"),
                status=status.HTTP_200_OK
            )
        
        return Response(
            error_response(
                message="Password change failed",
                errors=serializer.errors
            ),
            status=status.HTTP_400_BAD_REQUEST
        )


class PasswordResetRequestView(APIView):
    """
    API endpoint to request password reset
    POST /api/auth/password-reset/
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response(
                error_response(message="Email is required"),
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Django's PasswordResetForm handles the logic of finding the user and sending the email
        form = PasswordResetForm({'email': email})
        if form.is_valid():
            form.save(
                request=request,
                use_https=request.is_secure(),
                email_template_name='registration/password_reset_email.html',
                subject_template_name='registration/password_reset_subject.txt',
            )
            return Response(
                success_response(message="Password reset email sent if an account with that email exists"),
                status=status.HTTP_200_OK
            )
        
        return Response(
            error_response(message="Invalid data", errors=form.errors),
            status=status.HTTP_400_BAD_REQUEST
        )
