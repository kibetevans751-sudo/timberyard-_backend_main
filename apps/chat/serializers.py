"""
Chat Serializers
"""
from rest_framework import serializers
from .models import Conversation, Message
from apps.users.serializers import UserListSerializer
from apps.timber.serializers import TimberListSerializer


class MessageSerializer(serializers.ModelSerializer):
    sender = UserListSerializer(read_only=True)
    
    class Meta:
        model = Message
        fields = [
            'id', 'sender', 'message_type', 'content',
            'attachment', 'offer_amount', 'is_read',
            'read_at', 'created_at'
        ]
        read_only_fields = ['is_read', 'read_at', 'created_at']


class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['message_type', 'content', 'attachment', 'offer_amount']


class ConversationSerializer(serializers.ModelSerializer):
    participant_one = UserListSerializer(read_only=True)
    participant_two = UserListSerializer(read_only=True)
    timber = TimberListSerializer(read_only=True)
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    other_participant = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'participant_one', 'participant_two', 'timber',
            'last_message', 'unread_count', 'other_participant',
            'created_at', 'updated_at'
        ]
    
    def get_last_message(self, obj):
        last_msg = obj.messages.last()
        if last_msg:
            return MessageSerializer(last_msg).data
        return None
    
    def get_unread_count(self, obj):
        request = self.context.get('request')
        if request and request.user:
            return obj.messages.filter(
                is_read=False
            ).exclude(sender=request.user).count()
        return 0
    
    def get_other_participant(self, obj):
        request = self.context.get('request')
        if request and request.user:
            other = obj.participant_two if obj.participant_one == request.user else obj.participant_one
            return UserListSerializer(other).data
        return None


class ConversationCreateSerializer(serializers.Serializer):
    participant_id = serializers.IntegerField()
    timber_id = serializers.IntegerField(required=False)
    initial_message = serializers.CharField(required=False)
