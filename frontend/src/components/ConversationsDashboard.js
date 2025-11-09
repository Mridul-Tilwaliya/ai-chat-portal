import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { conversationAPI } from '../services/api';

const ConversationsDashboard = () => {
  const [conversations, setConversations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    loadConversations();
  }, []);

  const loadConversations = async () => {
    try {
      setLoading(true);
      const data = await conversationAPI.getAll();
      setConversations(data);
    } catch (error) {
      console.error('Error loading conversations:', error);
      alert('Failed to load conversations');
    } finally {
      setLoading(false);
    }
  };

  const filteredConversations = conversations.filter((conv) => {
    if (!searchQuery) return true;
    const query = searchQuery.toLowerCase();
    return (
      conv.title?.toLowerCase().includes(query) ||
      conv.summary?.toLowerCase().includes(query)
    );
  });

  const formatDate = (dateString) => {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const formatDuration = (seconds) => {
    if (!seconds) return 'N/A';
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}m ${secs}s`;
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Conversations
        </h1>
        <p className="text-gray-600">
          View and manage your past conversations
        </p>
      </div>

      <div className="mb-6">
        <input
          type="text"
          placeholder="Search conversations..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
        />
      </div>

      {loading ? (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          <p className="mt-2 text-gray-600">Loading conversations...</p>
        </div>
      ) : filteredConversations.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg shadow-sm">
          <p className="text-gray-600">
            {searchQuery
              ? 'No conversations match your search'
              : 'No conversations yet. Start a new chat!'}
          </p>
        </div>
      ) : (
        <div className="grid gap-4">
          {filteredConversations.map((conversation) => (
            <Link
              key={conversation.id}
              to={`/conversations/${conversation.id}`}
              className="block bg-white rounded-lg shadow-sm border border-gray-200 hover:shadow-md transition-shadow p-6"
            >
              <div className="flex justify-between items-start mb-2">
                <h3 className="text-lg font-semibold text-gray-900">
                  {conversation.title || `Conversation ${conversation.id}`}
                </h3>
                <span
                  className={`px-2 py-1 text-xs rounded-full ${
                    conversation.status === 'active'
                      ? 'bg-green-100 text-green-800'
                      : 'bg-gray-100 text-gray-800'
                  }`}
                >
                  {conversation.status}
                </span>
              </div>
              {conversation.summary && (
                <p className="text-gray-600 text-sm mb-3 line-clamp-2">
                  {conversation.summary}
                </p>
              )}
              <div className="flex items-center space-x-4 text-sm text-gray-500">
                <span>{formatDate(conversation.created_at)}</span>
                <span>•</span>
                <span>{conversation.message_count} messages</span>
                {conversation.duration_seconds && (
                  <>
                    <span>•</span>
                    <span>{formatDuration(conversation.duration_seconds)}</span>
                  </>
                )}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};

export default ConversationsDashboard;

