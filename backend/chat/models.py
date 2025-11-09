"""
Database models for the chat application.
"""
from django.db import models
from django.utils import timezone
try:
    from pgvector.django import VectorField
except ImportError:
    # Fallback if pgvector is not available
    VectorField = models.JSONField


class Conversation(models.Model):
    """Stores conversation metadata."""
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('ended', 'Ended'),
    ]
    
    title = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    summary = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata for analysis
    message_count = models.IntegerField(default=0)
    duration_seconds = models.IntegerField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return self.title or f"Conversation {self.id}"
    
    def end_conversation(self):
        """Mark conversation as ended and calculate duration."""
        self.status = 'ended'
        self.ended_at = timezone.now()
        if self.created_at:
            duration = (self.ended_at - self.created_at).total_seconds()
            self.duration_seconds = int(duration)
        self.save()


class Message(models.Model):
    """Stores individual messages in conversations."""
    
    SENDER_CHOICES = [
        ('user', 'User'),
        ('ai', 'AI'),
    ]
    
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    content = models.TextField()
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Embedding for semantic search (JSONField works without pgvector)
    embedding = models.JSONField(null=True, blank=True, default=list)
    
    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.sender}: {self.content[:50]}..."

