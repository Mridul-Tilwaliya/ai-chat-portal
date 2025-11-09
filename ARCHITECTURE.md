# Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend Layer                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Chat UI    │  │ Conversations│  │ Intelligence │     │
│  │  Component   │  │  Dashboard   │  │   Page      │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                 │                  │            │
│         └─────────────────┴──────────────────┘            │
│                          │                                 │
│                    API Service                            │
└──────────────────────────┼─────────────────────────────────┘
                           │
                           │ HTTP/SSE
                           │
┌──────────────────────────▼─────────────────────────────────┐
│                     Backend Layer                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Django REST Framework                      │  │
│  │  ┌──────────────┐  ┌──────────────┐                │  │
│  │  │   Views      │  │ Serializers  │                │  │
│  │  │  (API)       │  │  (Data)      │                │  │
│  │  └──────┬───────┘  └──────┬───────┘                │  │
│  │         │                  │                          │  │
│  │         └────────┬─────────┘                          │  │
│  │                  │                                     │  │
│  │            ┌─────▼─────┐                              │  │
│  │            │  Models   │                              │  │
│  │            └─────┬─────┘                              │  │
│  └──────────────────┼────────────────────────────────────┘  │
│                     │                                        │
│              ┌──────▼──────┐                                 │
│              │ AI Service  │                                 │
│              │  Module     │                                 │
│              └───┬────┬────┘                                 │
│                  │    │                                      │
└──────────────────┼────┼──────────────────────────────────────┘
                   │    │
        ┌──────────┘    └──────────┐
        │                           │
        ▼                           ▼
┌──────────────┐          ┌──────────────┐
│  PostgreSQL  │          │  LM Studio   │
│  Database    │          │  (Local LLM) │
│              │          │              │
│ - Conversations          │ - Chat       │
│ - Messages    │          │ - Summaries  │
│ - Embeddings  │          │ - Analysis   │
└──────────────┘          └──────────────┘
        │
        │
        ▼
┌──────────────┐
│ Sentence     │
│ Transformers │
│ (Embeddings) │
└──────────────┘
```

## Data Flow

### 1. Chat Flow (Real-time Streaming)

```
User Input
    │
    ▼
Frontend (ChatInterface)
    │
    ▼ POST /api/conversations/send_message/
Django View (send_message)
    │
    ├──► Save User Message to DB
    │    └──► Generate Embedding
    │
    └──► Call AI Service
         │
         ▼
    LM Studio API
         │
         ▼ (Streaming)
    SSE Response
         │
         ▼
    Frontend (Real-time Update)
         │
         ▼
    Save AI Message to DB
         └──► Generate Embedding
```

### 2. Conversation Storage Flow

```
Conversation Created
    │
    ▼
PostgreSQL (Conversations Table)
    │
    ├──► Messages Stored (Messages Table)
    │    └──► Embeddings Generated
    │
    └──► Metadata Updated
         - message_count
         - status
         - timestamps
```

### 3. Query Flow (Semantic Search)

```
User Query
    │
    ▼
Frontend (Intelligence Page)
    │
    ▼ POST /api/conversations/query_conversations/
Django View (query_conversations)
    │
    ├──► Generate Query Embedding
    │    └──► Sentence Transformers
    │
    ├──► Load All Ended Conversations
    │
    ├──► Semantic Search
    │    └──► Cosine Similarity
    │         └──► Find Relevant Messages
    │
    └──► Build Context
         │
         ▼
    LM Studio API (with context)
         │
         ▼
    Generate Answer
         │
         ▼
    Return Response
         └──► Answer + Relevant Conversations
```

### 4. Summary Generation Flow

```
User Ends Conversation
    │
    ▼
POST /api/conversations/end_conversation/
    │
    ├──► Load All Messages
    │
    ├──► Format for AI
    │
    └──► Call AI Service (generate_conversation_summary)
         │
         ▼
    LM Studio API
         │
         ▼
    Generated Summary
         │
         ▼
    Save to Conversation
         └──► Update Status to "ended"
```

## Component Details

### Backend Components

#### 1. Models (`chat/models.py`)
- **Conversation**: Stores conversation metadata
  - title, status, summary
  - timestamps, duration
  - message_count
  
- **Message**: Stores individual messages
  - content, sender (user/ai)
  - conversation (foreign key)
  - embedding (for semantic search)

#### 2. AI Service (`chat/ai_service.py`)
- **AIService Class**: Central AI operations
  - `generate_chat_response()`: Streaming chat
  - `generate_embedding()`: Text embeddings
  - `generate_conversation_summary()`: Summaries
  - `query_past_conversations()`: Semantic search
  - `analyze_conversation_sentiment()`: Analysis

#### 3. Views (`chat/views.py`)
- **ConversationViewSet**: REST API endpoints
  - `list()`: Get all conversations
  - `retrieve()`: Get conversation detail
  - `create_conversation()`: Create new
  - `send_message()`: Stream responses (SSE)
  - `end_conversation()`: End and summarize
  - `query_conversations()`: Query past chats

### Frontend Components

#### 1. ChatInterface (`components/ChatInterface.js`)
- Real-time chat UI
- SSE streaming handling
- Message state management
- Conversation lifecycle

#### 2. ConversationsDashboard (`components/ConversationsDashboard.js`)
- List all conversations
- Search functionality
- Navigation to details

#### 3. ConversationDetail (`components/ConversationDetail.js`)
- Full conversation view
- Message history display
- Summary display

#### 4. ConversationIntelligence (`components/ConversationIntelligence.js`)
- Query interface
- Results display
- Relevant excerpts

## Database Schema

```
Conversations
├── id (PK)
├── title
├── status (active/ended)
├── summary
├── created_at
├── updated_at
├── ended_at
├── message_count
└── duration_seconds

Messages
├── id (PK)
├── conversation_id (FK → Conversations)
├── content
├── sender (user/ai)
├── created_at
└── embedding (JSON/Vector)
```

## Technology Stack

### Backend
- **Django 4.2**: Web framework
- **Django REST Framework**: API framework
- **PostgreSQL**: Database
- **pgvector**: Vector extension (optional)
- **sentence-transformers**: Embeddings
- **OpenAI SDK**: LM Studio client

### Frontend
- **React 18**: UI library
- **React Router**: Routing
- **Tailwind CSS**: Styling
- **Axios**: HTTP client
- **Fetch API**: SSE streaming

### AI/ML
- **LM Studio**: Local LLM hosting
- **Sentence Transformers**: Embedding model (all-MiniLM-L6-v2)
- **Semantic Search**: Cosine similarity

## Security Considerations

1. **CORS**: Configured for development
2. **CSRF**: Django CSRF protection enabled
3. **Input Validation**: DRF serializers
4. **SQL Injection**: Django ORM protection
5. **Session Management**: Django sessions

## Performance Optimizations

1. **Database Indexing**: On status, created_at
2. **Embedding Caching**: Stored in database
3. **Streaming**: Reduces perceived latency
4. **Pagination**: For conversation lists
5. **Lazy Loading**: Frontend components

## Scalability Considerations

1. **Database**: Can scale with read replicas
2. **Caching**: Redis for embeddings (future)
3. **Vector DB**: Separate vector database (future)
4. **Load Balancing**: Multiple Django instances
5. **CDN**: Static file serving

## Future Enhancements

1. **WebSocket**: Real-time bidirectional communication
2. **Vector Database**: Dedicated vector DB (Pinecone, Weaviate)
3. **Caching Layer**: Redis for frequently accessed data
4. **Background Tasks**: Celery for async processing
5. **Multi-user Support**: Authentication and authorization
6. **File Uploads**: Document analysis
7. **Export Features**: PDF, JSON, Markdown export

