import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { conversationAPI } from '../services/api';

const ConversationDetail = () => {
  const { id } = useParams();
  const [conversation, setConversation] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadConversation();
  }, [id]);

  const loadConversation = async () => {
    try {
      setLoading(true);
      const data = await conversationAPI.getById(id);
      setConversation(data);
    } catch (error) {
      console.error('Error loading conversation:', error);
      alert('Failed to load conversation');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          <p className="mt-2 text-gray-600">Loading conversation...</p>
        </div>
      </div>
    );
  }

  if (!conversation) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 text-center">
          <p className="text-gray-600">Conversation not found</p>
          <Link
            to="/conversations"
            className="mt-4 inline-block text-primary-600 hover:text-primary-700"
          >
            Back to Conversations
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <Link
        to="/conversations"
        className="text-primary-600 hover:text-primary-700 mb-4 inline-block"
      >
        ← Back to Conversations
      </Link>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-6">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900 mb-2">
              {conversation.title || `Conversation ${conversation.id}`}
            </h1>
            <div className="flex items-center space-x-4 text-sm text-gray-600">
              <span>Created: {formatDate(conversation.created_at)}</span>
              {conversation.ended_at && (
                <span>Ended: {formatDate(conversation.ended_at)}</span>
              )}
              <span
                className={`px-2 py-1 rounded-full ${
                  conversation.status === 'active'
                    ? 'bg-green-100 text-green-800'
                    : 'bg-gray-100 text-gray-800'
                }`}
              >
                {conversation.status}
              </span>
            </div>
          </div>
        </div>

        {conversation.summary && (
          <div className="mt-4 p-4 bg-gray-50 rounded-lg">
            <h3 className="font-semibold text-gray-900 mb-2">Summary</h3>
            <p className="text-gray-700">{conversation.summary}</p>
          </div>
        )}
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">
          Messages ({conversation.messages?.length || 0})
        </h2>
        <div className="space-y-4">
          {conversation.messages && conversation.messages.length > 0 ? (
            conversation.messages.map((message) => (
              <div
                key={message.id}
                className={`flex ${
                  message.sender === 'user' ? 'justify-end' : 'justify-start'
                }`}
              >
                <div
                  className={`max-w-3xl rounded-lg px-4 py-2 ${
                    message.sender === 'user'
                      ? 'bg-primary-600 text-white'
                      : 'bg-gray-100 text-gray-900'
                  }`}
                >
                  <div className="whitespace-pre-wrap">{message.content}</div>
                  <div
                    className={`text-xs mt-1 ${
                      message.sender === 'user'
                        ? 'text-primary-100'
                        : 'text-gray-500'
                    }`}
                  >
                    {formatDate(message.created_at)}
                  </div>
                </div>
              </div>
            ))
          ) : (
            <p className="text-gray-600 text-center">No messages</p>
          )}
        </div>
      </div>
    </div>
  );
};

export default ConversationDetail;

