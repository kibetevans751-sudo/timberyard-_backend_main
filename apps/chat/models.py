"""
Chat Models
Real-time messaging between buyers and sellers
"""
from django.db import models
from apps.users.models import User
from apps.timber.models import Timber


class Conversation(models.Model):
    """
    Conversation between two users
    """
    participant_one = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='conversations_as_participant_one'
    )
    participant_two = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='conversations_as_participant_two'
    )
    timber = models.ForeignKey(
        Timber,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='conversations'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'conversations'
        unique_together = ['participant_one', 'participant_two', 'timber']
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Conversation between {self.participant_one.username} and {self.participant_two.username}"


class Message(models.Model):
    """
    Individual message in a conversation
    """
    MESSAGE_TYPE_CHOICES = (
        ('text', 'Text'),
        ('image', 'Image'),
        ('file', 'File'),
        ('offer', 'Offer'),
    )
    
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )
    message_type = models.CharField(
        max_length=10,
        choices=MESSAGE_TYPE_CHOICES,
        default='text'
    )
    content = models.TextField()
    attachment = models.FileField(upload_to='chat_attachments/', null=True, blank=True)
    
    # Offer details (if message_type is 'offer')
    offer_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'messages'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['sender']),
        ]
    
    def __str__(self):
        return f"Message from {self.sender.username} at {self.created_at}"
