import React, { useState } from 'react';
import { conversationAPI } from '../services/api';

const ConversationIntelligence = () => {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleQuery = async () => {
    if (!query.trim()) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await conversationAPI.query(query);
      setResult(data);
    } catch (err) {
      console.error('Error querying conversations:', err);
      setError('Failed to query conversations. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleQuery();
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          Conversation Intelligence
        </h1>
        <p className="text-gray-600">
          Ask questions about your past conversations and get intelligent insights
        </p>
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-6">
        <div className="flex space-x-4">
          <div className="flex-1">
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="e.g., What did I discuss about travel last week?"
              rows="3"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 resize-none"
              disabled={loading}
            />
          </div>
          <button
            onClick={handleQuery}
            disabled={loading || !query.trim()}
            className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed self-end"
          >
            {loading ? 'Querying...' : 'Query'}
          </button>
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-800 rounded-lg p-4 mb-6">
          {error}
        </div>
      )}

      {loading && (
        <div className="text-center py-12 bg-white rounded-lg shadow-sm">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          <p className="mt-2 text-gray-600">Analyzing conversations...</p>
        </div>
      )}

      {result && (
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              Answer
            </h2>
            <p className="text-gray-700 whitespace-pre-wrap">
              {result.answer}
            </p>
          </div>

          {result.relevant_conversations &&
            result.relevant_conversations.length > 0 && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  Relevant Conversations
                </h2>
                <div className="space-y-4">
                  {result.relevant_conversations.map((conv, idx) => (
                    <div
                      key={idx}
                      className="border border-gray-200 rounded-lg p-4"
                    >
                      <div className="flex justify-between items-start mb-2">
                        <h3 className="font-semibold text-gray-900">
                          {conv.title}
                        </h3>
                        <span className="text-sm text-gray-500">
                          Relevance: {(conv.relevance_score * 100).toFixed(1)}%
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 mb-3">
                        {new Date(conv.date).toLocaleDateString()}
                      </p>
                      {conv.excerpts && conv.excerpts.length > 0 && (
                        <div className="space-y-2">
                          <p className="text-sm font-medium text-gray-700">
                            Relevant excerpts:
                          </p>
                          {conv.excerpts.map((excerpt, eIdx) => (
                            <div
                              key={eIdx}
                              className="bg-gray-50 rounded p-3 text-sm"
                            >
                              <span className="font-medium text-primary-600">
                                {excerpt.sender.toUpperCase()}:
                              </span>{' '}
                              {excerpt.content}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
        </div>
      )}

      {!result && !loading && !error && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12 text-center">
          <p className="text-gray-600">
            Enter a question above to query your past conversations
          </p>
        </div>
      )}
    </div>
  );
};

export default ConversationIntelligence;

