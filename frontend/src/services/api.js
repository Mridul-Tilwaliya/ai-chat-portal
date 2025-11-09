/**
 * API service for communicating with Django backend.
 */
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true,
});

/**
 * Conversation API methods
 */
export const conversationAPI = {
  /**
   * Get all conversations
   */
  getAll: async () => {
    const response = await api.get('/conversations/');
    return response.data;
  },

  /**
   * Get a specific conversation with messages
   */
  getById: async (id) => {
    const response = await api.get(`/conversations/${id}/`);
    return response.data;
  },

  /**
   * Create a new conversation
   */
  create: async (title = '') => {
    const response = await api.post('/conversations/create_conversation/', {
      title,
    });
    return response.data;
  },

  /**
   * Send a message in a conversation (streaming)
   */
  sendMessage: async (conversationId, content, onChunk) => {
    const response = await fetch(`${API_BASE_URL}/conversations/send_message/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include',
      body: JSON.stringify({
        conversation_id: conversationId,
        content,
      }),
    });

    if (!response.ok) {
      throw new Error('Failed to send message');
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6));
            onChunk(data);
            if (data.done) return;
          } catch (e) {
            console.error('Error parsing SSE data:', e);
          }
        }
      }
    }
  },

  /**
   * End a conversation
   */
  end: async (conversationId) => {
    const response = await api.post('/conversations/end_conversation/', {
      conversation_id: conversationId,
    });
    return response.data;
  },

  /**
   * Query past conversations
   */
  query: async (query, limit = 5) => {
    const response = await api.post('/conversations/query_conversations/', {
      query,
      limit,
    });
    return response.data;
  },
};

export default api;

