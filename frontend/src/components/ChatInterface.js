import React, { useState, useEffect, useRef } from 'react';
import { conversationAPI } from '../services/api';

// Main chat interface component

const ChatInterface = () => {
  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const messagesEndRef = useRef(null);
  const currentStreamingMessageRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const startNewConversation = async () => {
    try {
      const conversation = await conversationAPI.create();
      setConversationId(conversation.id);
      setMessages([]);
    } catch (error) {
      console.error('Error creating conversation:', error);
      alert('Failed to create conversation');
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;

    let currentConvId = conversationId;
    
    // Create conversation if it doesn't exist
    if (!currentConvId) {
      try {
        const conv = await conversationAPI.create();
        currentConvId = conv.id;
        setConversationId(currentConvId);
      } catch (error) {
        console.error('Error creating conversation:', error);
        alert('Failed to create conversation');
        return;
      }
    }

    const userMessage = input.trim();
    setInput('');
    setIsLoading(true);
    setIsStreaming(true);

    // Add user message to UI
    const newUserMessage = {
      id: Date.now(),
      content: userMessage,
      sender: 'user',
      created_at: new Date().toISOString(),
    };
    setMessages(prev => [...prev, newUserMessage]);

    // Initialize streaming AI message
    const aiMessageId = Date.now() + 1;
    currentStreamingMessageRef.current = {
      id: aiMessageId,
      content: '',
      sender: 'ai',
      created_at: new Date().toISOString(),
    };
    setMessages(prev => [...prev, currentStreamingMessageRef.current]);

    try {
      await conversationAPI.sendMessage(
        currentConvId,
        userMessage,
        (chunk) => {
          if (chunk.done) {
            setIsStreaming(false);
            setIsLoading(false);
          } else {
            // Update streaming message
            currentStreamingMessageRef.current.content += chunk.content;
            setMessages(prev => {
              const updated = [...prev];
              const index = updated.findIndex(m => m.id === aiMessageId);
              if (index !== -1) {
                updated[index] = { ...currentStreamingMessageRef.current };
              }
              return updated;
            });
          }
        }
      );
    } catch (error) {
      console.error('Error sending message:', error);
      setIsLoading(false);
      setIsStreaming(false);
      // Remove the failed AI message
      setMessages(prev => prev.filter(m => m.id !== aiMessageId));
      alert('Failed to send message. Please try again.');
    }
  };

  const endConversation = async () => {
    if (!conversationId) return;

    try {
      setIsLoading(true);
      const updated = await conversationAPI.end(conversationId);
      setMessages(prev => prev.map(m => m));
      alert('Conversation ended. Summary generated!');
      setConversationId(null);
      setMessages([]);
    } catch (error) {
      console.error('Error ending conversation:', error);
      alert('Failed to end conversation');
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="max-w-4xl mx-auto">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="mb-8">
                <h2 className="text-3xl font-bold text-gray-900 mb-2">
                  Start a New Conversation
                </h2>
                <p className="text-gray-600">
                  Begin chatting with the AI assistant
                </p>
              </div>
              <button
                onClick={startNewConversation}
                className="px-6 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
              >
                New Conversation
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              {messages.map((message) => (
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
                        : 'bg-white text-gray-900 shadow-sm border border-gray-200'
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
                      {new Date(message.created_at).toLocaleTimeString()}
                    </div>
                  </div>
                </div>
              ))}
              {isStreaming && (
                <div className="flex justify-start">
                  <div className="bg-white rounded-lg px-4 py-2 shadow-sm border border-gray-200">
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>
      </div>

      <div className="border-t border-gray-200 bg-white px-4 py-4">
        <div className="max-w-4xl mx-auto flex items-end space-x-4">
          <div className="flex-1">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message..."
              rows="1"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 resize-none"
              disabled={isLoading}
            />
          </div>
          <div className="flex space-x-2">
            {conversationId && (
              <button
                onClick={endConversation}
                disabled={isLoading}
                className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors disabled:opacity-50"
              >
                End Chat
              </button>
            )}
            <button
              onClick={sendMessage}
              disabled={isLoading || !input.trim()}
              className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;

