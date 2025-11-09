"""
AI integration module for chat and conversation analysis.
Handles LLM interactions, embeddings, and intelligent conversation analysis.
"""
import os
import json
import time
from typing import List, Dict, Optional, Generator
from openai import OpenAI
from sentence_transformers import SentenceTransformer
import numpy as np
from django.conf import settings
from .models import Conversation, Message


class AIService:
    """Service class for AI operations."""
    
    def __init__(self):
        """Initialize AI service with LM Studio client and embedding model."""
        # LM Studio client (OpenAI-compatible API)
        self.client = OpenAI(
            base_url=settings.LM_STUDIO_BASE_URL,
            api_key=settings.LM_STUDIO_API_KEY
        )
        
        # Embedding model - lazy load to avoid blocking server startup
        self._embedding_model = None
        self.embedding_dim = 384
    
    @property
    def embedding_model(self):
        """Lazy load embedding model when first needed."""
        if self._embedding_model is None:
            try:
                self._embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                # If model fails to load, create a dummy model
                print(f"Warning: Could not load embedding model: {e}")
                # Return None and handle in generate_embedding
                return None
        return self._embedding_model
    
    def generate_chat_response(
        self,
        messages: List[Dict[str, str]],
        stream: bool = True
    ) -> Generator[str, None, None]:
        """
        Generate AI chat response with streaming support.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            stream: Whether to stream the response
            
        Yields:
            Token strings as they are generated
        """
        try:
            # Check if LM Studio is accessible
            import requests
            try:
                base_url = settings.LM_STUDIO_BASE_URL.replace('/v1', '')
                requests.get(base_url, timeout=3)
            except requests.exceptions.ConnectionError:
                yield "[Error: Cannot connect to LM Studio. Please make sure LM Studio is running on http://localhost:1234. Open LM Studio, go to 'Local Server' tab, and click 'Start Server'.]"
                return
            except Exception:
                pass  # Continue anyway, let the API call handle it
            
            response = self.client.chat.completions.create(
                model="",  # LM Studio uses empty string or model name
                messages=messages,
                temperature=0.7,
                max_tokens=1000,
                stream=stream
            )
            
            if stream:
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
            else:
                yield response.choices[0].message.content
                
        except Exception as e:
            error_msg = str(e)
            if "Connection" in error_msg or "connection" in error_msg or "refused" in error_msg.lower():
                yield "[Error: Cannot connect to LM Studio. Please:\n1. Open LM Studio\n2. Download a model if needed\n3. Go to 'Local Server' tab\n4. Click 'Start Server'\n5. Make sure it's running on http://localhost:1234]"
            else:
                yield f"[Error: {error_msg}]"
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for text.
        
        Args:
            text: Input text to embed
            
        Returns:
            List of float values representing the embedding
        """
        try:
            model = self.embedding_model
            if model is None:
                # Return zero vector if model not available
                return [0.0] * self.embedding_dim
            embedding = model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            # Return zero vector on error
            return [0.0] * self.embedding_dim
    
    def generate_conversation_summary(self, messages: List[Dict[str, str]]) -> str:
        """
        Generate a summary of the conversation.
        
        Args:
            messages: List of conversation messages
            
        Returns:
            Generated summary string
        """
        # Prepare context for summary generation
        conversation_text = "\n".join([
            f"{msg['role'].capitalize()}: {msg['content']}"
            for msg in messages
        ])
        
        prompt = f"""Please provide a concise summary of the following conversation. 
Focus on key topics, decisions, and important points discussed.

Conversation:
{conversation_text}

Summary:"""
        
        try:
            response = self.client.chat.completions.create(
                model="",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that creates concise conversation summaries."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=300,
                stream=False
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Summary generation failed: {str(e)}"
    
    def analyze_conversation_sentiment(self, messages: List[Dict[str, str]]) -> Dict[str, any]:
        """
        Analyze conversation sentiment and extract key insights.
        
        Args:
            messages: List of conversation messages
            
        Returns:
            Dictionary with analysis results
        """
        conversation_text = "\n".join([
            f"{msg['role'].capitalize()}: {msg['content']}"
            for msg in messages
        ])
        
        prompt = f"""Analyze the following conversation and provide:
1. Overall sentiment (positive, neutral, negative)
2. Key topics discussed (comma-separated)
3. Any decisions made
4. Action items if any

Conversation:
{conversation_text}

Provide your analysis in JSON format with keys: sentiment, topics, decisions, action_items."""
        
        try:
            response = self.client.chat.completions.create(
                model="",
                messages=[
                    {"role": "system", "content": "You are a conversation analyst. Respond only with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=400,
                stream=False
            )
            
            result_text = response.choices[0].message.content.strip()
            # Try to extract JSON from response
            if result_text.startswith("```json"):
                result_text = result_text[7:-3]
            elif result_text.startswith("```"):
                result_text = result_text[3:-3]
            
            analysis = json.loads(result_text)
            return analysis
        except Exception as e:
            return {
                "sentiment": "neutral",
                "topics": [],
                "decisions": [],
                "action_items": [],
                "error": str(e)
            }
    
    def query_past_conversations(
        self,
        query: str,
        conversations: List[Conversation],
        limit: int = 5
    ) -> Dict[str, any]:
        """
        Query past conversations using semantic search.
        
        Args:
            query: User's question about past conversations
            conversations: List of Conversation objects to search
            limit: Maximum number of relevant conversations to return
            
        Returns:
            Dictionary with answer and relevant excerpts
        """
        # Generate embedding for the query
        query_embedding = self.generate_embedding(query)
        
        # Find relevant messages using semantic similarity
        relevant_messages = []
        conversation_scores = {}
        
        for conv in conversations:
            if conv.status != 'ended':
                continue
                
            # Get all messages for this conversation
            messages = conv.messages.all()
            max_similarity = 0.0
            best_messages = []
            
            for msg in messages:
                if msg.embedding:
                    # Calculate cosine similarity
                    similarity = self._cosine_similarity(
                        query_embedding,
                        msg.embedding
                    )
                    
                    if similarity > max_similarity:
                        max_similarity = similarity
                    
                    if similarity > 0.3:  # Threshold for relevance
                        best_messages.append({
                            'content': msg.content,
                            'sender': msg.sender,
                            'similarity': similarity
                        })
            
            if max_similarity > 0.3:
                conversation_scores[conv.id] = {
                    'conversation': conv,
                    'score': max_similarity,
                    'messages': sorted(best_messages, key=lambda x: x['similarity'], reverse=True)[:3]
                }
        
        # Sort by relevance score
        sorted_conversations = sorted(
            conversation_scores.values(),
            key=lambda x: x['score'],
            reverse=True
        )[:limit]
        
        # Prepare context for AI to answer the query
        context_parts = []
        for item in sorted_conversations:
            conv = item['conversation']
            context_parts.append(f"Conversation: {conv.title or f'Conversation {conv.id}'} (Date: {conv.created_at.date()})")
            for msg in item['messages']:
                context_parts.append(f"  {msg['sender'].upper()}: {msg['content']}")
        
        context = "\n".join(context_parts) if context_parts else "No relevant conversations found."
        
        # Generate answer using AI
        prompt = f"""Based on the following past conversations, answer the user's question.
If the information is not available in the conversations, say so.

User's question: {query}

Relevant conversation excerpts:
{context}

Provide a clear, concise answer:"""
        
        try:
            response = self.client.chat.completions.create(
                model="",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that answers questions about past conversations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=500,
                stream=False
            )
            
            answer = response.choices[0].message.content.strip()
            
            return {
                "answer": answer,
                "relevant_conversations": [
                    {
                        "id": item['conversation'].id,
                        "title": item['conversation'].title or f"Conversation {item['conversation'].id}",
                        "date": item['conversation'].created_at.isoformat(),
                        "relevance_score": round(item['score'], 3),
                        "excerpts": item['messages']
                    }
                    for item in sorted_conversations
                ]
            }
        except Exception as e:
            return {
                "answer": f"Error generating response: {str(e)}",
                "relevant_conversations": []
            }
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        try:
            # Handle both list and numpy array inputs
            if not vec1 or not vec2:
                return 0.0
            v1 = np.array(vec1, dtype=np.float32)
            v2 = np.array(vec2, dtype=np.float32)
            
            # Check if vectors have same length
            if len(v1) != len(v2):
                return 0.0
            
            dot_product = np.dot(v1, v2)
            norm1 = np.linalg.norm(v1)
            norm2 = np.linalg.norm(v2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            similarity = float(dot_product / (norm1 * norm2))
            # Clamp to [-1, 1] range
            return max(-1.0, min(1.0, similarity))
        except Exception:
            # Return 0 on any error - could log this in production
            return 0.0


# Global instance
ai_service = AIService()

