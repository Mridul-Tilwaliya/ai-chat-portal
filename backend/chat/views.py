"""
API views for the chat application.
"""
import json
from django.http import StreamingHttpResponse
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Conversation, Message
from .serializers import (
    ConversationListSerializer,
    ConversationDetailSerializer,
    CreateConversationSerializer,
    SendMessageSerializer,
    EndConversationSerializer,
    QueryConversationsSerializer,
)
from .ai_service import ai_service


class ConversationViewSet(viewsets.ModelViewSet):
    """ViewSet for conversation operations."""
    
    queryset = Conversation.objects.all()
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'retrieve':
            return ConversationDetailSerializer
        return ConversationListSerializer
    
    def list(self, request):
        """Get all conversations."""
        conversations = Conversation.objects.all()
        serializer = self.get_serializer(conversations, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, pk=None):
        """Get a specific conversation with messages."""
        try:
            conversation = Conversation.objects.get(pk=pk)
            serializer = self.get_serializer(conversation)
            return Response(serializer.data)
        except Conversation.DoesNotExist:
            return Response(
                {"error": "Conversation not found"},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['post'])
    def create_conversation(self, request):
        """Create a new conversation."""
        serializer = CreateConversationSerializer(data=request.data)
        if serializer.is_valid():
            title = serializer.validated_data.get('title', '')
            conversation = Conversation.objects.create(title=title)
            return Response(
                ConversationListSerializer(conversation).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def send_message(self, request):
        """Send a message in a conversation."""
        serializer = SendMessageSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        conversation_id = serializer.validated_data['conversation_id']
        user_content = serializer.validated_data['content']
        
        try:
            conversation = Conversation.objects.get(pk=conversation_id)
        except Conversation.DoesNotExist:
            return Response(
                {"error": "Conversation not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Save user message
        user_message = Message.objects.create(
            conversation=conversation,
            content=user_content,
            sender='user'
        )
        
        # Generate embedding for user message
        embedding = ai_service.generate_embedding(user_content)
        user_message.embedding = embedding
        user_message.save()
        
        # Get conversation history
        previous_messages = conversation.messages.all().order_by('created_at')
        messages_for_ai = []
        
        for msg in previous_messages:
            role = 'user' if msg.sender == 'user' else 'assistant'
            messages_for_ai.append({
                'role': role,
                'content': msg.content
            })
        
        # Generate AI response with streaming
        def generate():
            full_response = ""
            for chunk in ai_service.generate_chat_response(messages_for_ai, stream=True):
                full_response += chunk
                yield f"data: {json.dumps({'content': chunk, 'done': False})}\n\n"
            
            # Save AI response
            ai_message = Message.objects.create(
                conversation=conversation,
                content=full_response,
                sender='ai'
            )
            
            # Generate embedding for AI message
            embedding = ai_service.generate_embedding(full_response)
            ai_message.embedding = embedding
            ai_message.save()
            
            # Update conversation message count
            conversation.message_count = conversation.messages.count()
            conversation.save()
            
            yield f"data: {json.dumps({'content': '', 'done': True, 'message_id': ai_message.id})}\n\n"
        
        response = StreamingHttpResponse(
            generate(),
            content_type='text/event-stream'
        )
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        return response
    
    @action(detail=False, methods=['post'])
    def end_conversation(self, request):
        """End a conversation and generate summary."""
        serializer = EndConversationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        conversation_id = serializer.validated_data['conversation_id']
        
        try:
            conversation = Conversation.objects.get(pk=conversation_id)
        except Conversation.DoesNotExist:
            return Response(
                {"error": "Conversation not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if conversation.status == 'ended':
            return Response(
                {"error": "Conversation already ended"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get all messages
        messages = conversation.messages.all().order_by('created_at')
        messages_for_ai = []
        
        for msg in messages:
            role = 'user' if msg.sender == 'user' else 'assistant'
            messages_for_ai.append({
                'role': role,
                'content': msg.content
            })
        
        # Generate summary
        summary = ai_service.generate_conversation_summary(messages_for_ai)
        
        # If no title, generate one from summary
        if not conversation.title:
            conversation.title = summary[:50] + "..." if len(summary) > 50 else summary
        
        # End conversation
        conversation.end_conversation()
        conversation.summary = summary
        conversation.save()
        
        return Response(
            ConversationDetailSerializer(conversation).data,
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['post'])
    def query_conversations(self, request):
        """Query AI about past conversations."""
        serializer = QueryConversationsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        query = serializer.validated_data['query']
        limit = serializer.validated_data.get('limit', 5)
        
        # Get all ended conversations
        conversations = Conversation.objects.filter(status='ended').order_by('-created_at')
        
        # Query using AI service
        result = ai_service.query_past_conversations(query, list(conversations), limit)
        
        return Response(result, status=status.HTTP_200_OK)

