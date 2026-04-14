"""
Chat Views
"""
from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q
from django.utils import timezone

from .models import Conversation, Message
from .serializers import (
    ConversationSerializer,
    ConversationCreateSerializer,
    MessageSerializer,
    MessageCreateSerializer
)
from apps.users.models import User
from apps.timber.models import Timber
from utils.response import success_response, error_response


class ConversationListView(generics.ListAPIView):
    """
    GET /api/chat/conversations/
    List user's conversations
    """
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return Conversation.objects.filter(
            Q(participant_one=user) | Q(participant_two=user)
        )


class ConversationCreateView(APIView):
    """
    POST /api/chat/conversations/
    Create or get existing conversation
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ConversationCreateSerializer(data=request.data)
        if serializer.is_valid():
            participant_id = serializer.validated_data['participant_id']
            timber_id = serializer.validated_data.get('timber_id')
            initial_message = serializer.validated_data.get('initial_message')
            
            try:
                other_user = User.objects.get(id=participant_id)
            except User.DoesNotExist:
                return Response(
                    error_response(message="User not found"),
                    status=status.HTTP_404_NOT_FOUND
                )
            
            timber = None
            if timber_id:
                try:
                    timber = Timber.objects.get(id=timber_id)
                except Timber.DoesNotExist:
                    pass
            
            # Get or create conversation
            conversation = Conversation.objects.filter(
                Q(participant_one=request.user, participant_two=other_user) |
                Q(participant_one=other_user, participant_two=request.user),
                timber=timber
            ).first()
            
            if not conversation:
                conversation = Conversation.objects.create(
                    participant_one=request.user,
                    participant_two=other_user,
                    timber=timber
                )
            
            # Send initial message if provided
            if initial_message:
                Message.objects.create(
                    conversation=conversation,
                    sender=request.user,
                    content=initial_message
                )
            
            return Response(
                success_response(
                    message="Conversation created",
                    data=ConversationSerializer(conversation, context={'request': request}).data
                ),
                status=status.HTTP_201_CREATED
            )
        
        return Response(
            error_response(message="Invalid data", errors=serializer.errors),
            status=status.HTTP_400_BAD_REQUEST
        )


class ConversationDetailView(generics.RetrieveAPIView):
    """
    GET /api/chat/conversations/<id>/
    Get conversation details
    """
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return Conversation.objects.filter(
            Q(participant_one=user) | Q(participant_two=user)
        )


class MessageListView(generics.ListAPIView):
    """
    GET /api/chat/conversations/<conversation_id>/messages/
    List messages in a conversation
    """
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        conversation_id = self.kwargs['conversation_id']
        user = self.request.user
        
        # Verify user is participant
        conversation = Conversation.objects.filter(
            id=conversation_id
        ).filter(
            Q(participant_one=user) | Q(participant_two=user)
        ).first()
        
        if not conversation:
            return Message.objects.none()
        
        # Mark messages as read
        Message.objects.filter(
            conversation=conversation
        ).exclude(sender=user).update(
            is_read=True,
            read_at=timezone.now()
        )
        
        return Message.objects.filter(conversation=conversation)


class MessageCreateView(generics.CreateAPIView):
    """
    POST /api/chat/conversations/<conversation_id>/messages/
    Send message in conversation
    """
    serializer_class = MessageCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, conversation_id):
        try:
            conversation = Conversation.objects.filter(
                id=conversation_id
            ).filter(
                Q(participant_one=request.user) | Q(participant_two=request.user)
            ).first()
            
            if not conversation:
                return Response(
                    error_response(message="Conversation not found"),
                    status=status.HTTP_404_NOT_FOUND
                )
            
            serializer = self.get_serializer(data=request.data)
            if serializer.is_valid():
                message = serializer.save(
                    conversation=conversation,
                    sender=request.user
                )
                
                # Update conversation timestamp
                conversation.save()
                
                return Response(
                    success_response(
                        message="Message sent",
                        data=MessageSerializer(message).data
                    ),
                    status=status.HTTP_201_CREATED
                )
            
            return Response(
                error_response(message="Message send failed", errors=serializer.errors),
                status=status.HTTP_400_BAD_REQUEST
            )
        
        except Exception as e:
            return Response(
                error_response(message=str(e)),
                status=status.HTTP_400_BAD_REQUEST
            )
