"""
Serializers for the chat API.
"""
from rest_framework import serializers
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model."""
    
    class Meta:
        model = Message
        fields = ['id', 'content', 'sender', 'created_at']
        read_only_fields = ['id', 'created_at']


class ConversationListSerializer(serializers.ModelSerializer):
    """Serializer for conversation list view."""
    
    message_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'status', 'summary', 'created_at',
            'updated_at', 'ended_at', 'message_count', 'duration_seconds'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'ended_at']


class ConversationDetailSerializer(serializers.ModelSerializer):
    """Serializer for conversation detail view with messages."""
    
    messages = MessageSerializer(many=True, read_only=True)
    message_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'status', 'summary', 'created_at',
            'updated_at', 'ended_at', 'message_count', 'duration_seconds',
            'messages'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'ended_at']


class CreateConversationSerializer(serializers.Serializer):
    """Serializer for creating a new conversation."""
    
    title = serializers.CharField(max_length=255, required=False, allow_blank=True)


class SendMessageSerializer(serializers.Serializer):
    """Serializer for sending a message."""
    
    content = serializers.CharField(required=True)
    conversation_id = serializers.IntegerField(required=True)


class EndConversationSerializer(serializers.Serializer):
    """Serializer for ending a conversation."""
    
    conversation_id = serializers.IntegerField(required=True)


class QueryConversationsSerializer(serializers.Serializer):
    """Serializer for querying past conversations."""
    
    query = serializers.CharField(required=True)
    limit = serializers.IntegerField(default=5, min_value=1, max_value=20)

