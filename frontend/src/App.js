import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import ChatInterface from './components/ChatInterface';
import ConversationsDashboard from './components/ConversationsDashboard';
import ConversationDetail from './components/ConversationDetail';
import ConversationIntelligence from './components/ConversationIntelligence';
import Navbar from './components/Navbar';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <Routes>
          <Route path="/" element={<Navigate to="/chat" replace />} />
          <Route path="/chat" element={<ChatInterface />} />
          <Route path="/conversations" element={<ConversationsDashboard />} />
          <Route path="/conversations/:id" element={<ConversationDetail />} />
          <Route path="/intelligence" element={<ConversationIntelligence />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;

