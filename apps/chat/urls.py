"""
Chat URL Configuration
"""
from django.urls import path
from .views import (
    ConversationListView,
    ConversationCreateView,
    ConversationDetailView,
    MessageListView,
    MessageCreateView
)

app_name = 'chat'

urlpatterns = [
    # Conversations
    path('conversations/', ConversationListView.as_view(), name='conversation_list'),
    path('conversations/create/', ConversationCreateView.as_view(), name='conversation_create'),
    path('conversations/<int:pk>/', ConversationDetailView.as_view(), name='conversation_detail'),
    
    # Messages
    path('conversations/<int:conversation_id>/messages/', MessageListView.as_view(), name='message_list'),
    path('conversations/<int:conversation_id>/messages/send/', MessageCreateView.as_view(), name='message_create'),
]
