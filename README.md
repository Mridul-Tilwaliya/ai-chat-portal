# AI Chat Portal - Full Stack Application

A comprehensive full-stack web application for intelligent chat management and conversation analysis. Built with Django REST Framework backend and React frontend, featuring AI-powered conversation intelligence, semantic search, and real-time streaming chat.

## 🚀 Features

### Core Functionality
- **Real-time Chat Interface**: Stream responses from LLM using Server-Sent Events (SSE)
- **Conversation Management**: Store, organize, and archive conversations
- **AI-Powered Summaries**: Automatic conversation summaries when conversations end
- **Semantic Search**: Query past conversations using natural language
- **Conversation Intelligence**: Ask questions about past conversations and get intelligent insights

### Technical Highlights
- **Backend**: Django REST Framework with PostgreSQL
- **Frontend**: React with Tailwind CSS
- **AI Integration**: LM Studio (local LLM) with OpenAI-compatible API
- **Embeddings**: Sentence Transformers for semantic search
- **Real-time Streaming**: Server-Sent Events for token-by-token responses
- **Vector Search**: Semantic similarity search across conversation history

## 📋 Prerequisites

- Python 3.8+
- Node.js 16+
- PostgreSQL 12+ (with pgvector extension optional)
- LM Studio installed and running (for local LLM)

## 🛠️ Setup Instructions

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure database:**
   - Create a PostgreSQL database named `ai_chat_portal`
   - Update `.env` file with your database credentials:
     ```env
     DB_NAME=ai_chat_portal
     DB_USER=postgres
     DB_PASSWORD=your_password
     DB_HOST=localhost
     DB_PORT=5432
     ```

5. **Set up pgvector extension (optional but recommended):**
   ```bash
   python manage.py setup_pgvector
   ```
   Or manually in PostgreSQL:
   ```sql
   CREATE EXTENSION vector;
   ```

6. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

7. **Create superuser (optional):**
   ```bash
   python manage.py createsuperuser
   ```

8. **Load sample data (optional):**
   ```bash
   python manage.py load_sample_data
   ```

9. **Start development server:**
   ```bash
   python manage.py runserver
   ```

   Backend will run on `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Configure API URL (optional):**
   Create `.env` file in frontend directory:
   ```env
   REACT_APP_API_URL=http://localhost:8000/api
   ```

4. **Start development server:**
   ```bash
   npm start
   ```

   Frontend will run on `http://localhost:3000`

### LM Studio Setup

1. **Download and install LM Studio:**
   - Visit https://lmstudio.ai/
   - Download and install the application

2. **Download a model:**
   - Open LM Studio
   - Go to "Search" tab
   - Download a model (recommended: Llama 2 7B or Mistral 7B)

3. **Start local server:**
   - Go to "Local Server" tab
   - Click "Start Server"
   - Server runs on `http://localhost:1234`

4. **Verify connection:**
   - The backend is configured to use `http://localhost:1234/v1`
   - Ensure LM Studio server is running before starting the backend

## 📁 Project Structure

```
ai-chat-portal/
├── backend/
│   ├── config/              # Django project settings
│   ├── chat/                # Main chat application
│   │   ├── models.py        # Database models
│   │   ├── views.py         # API views
│   │   ├── serializers.py   # DRF serializers
│   │   ├── ai_service.py     # AI integration module
│   │   └── urls.py          # URL routing
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── services/        # API service
│   │   └── App.js
│   ├── public/
│   └── package.json
└── README.md
```

## 🔌 API Documentation

### Base URL
```
http://localhost:8000/api
```

### Endpoints

#### 1. Get All Conversations
```
GET /api/conversations/
```
Returns list of all conversations with basic metadata.

**Response:**
```json
[
  {
    "id": 1,
    "title": "Planning a Trip to Japan",
    "status": "ended",
    "summary": "Discussed travel plans...",
    "created_at": "2024-10-15T10:00:00Z",
    "message_count": 8,
    "duration_seconds": 1800
  }
]
```

#### 2. Get Conversation Detail
```
GET /api/conversations/{id}/
```
Returns conversation with full message history.

**Response:**
```json
{
  "id": 1,
  "title": "Planning a Trip to Japan",
  "status": "ended",
  "messages": [
    {
      "id": 1,
      "content": "I'm planning a trip to Japan...",
      "sender": "user",
      "created_at": "2024-10-15T10:00:00Z"
    }
  ]
}
```

#### 3. Create Conversation
```
POST /api/conversations/create_conversation/
```
Creates a new conversation.

**Request:**
```json
{
  "title": "New Conversation"  // Optional
}
```

#### 4. Send Message (Streaming)
```
POST /api/conversations/send_message/
```
Sends a message and streams AI response.

**Request:**
```json
{
  "conversation_id": 1,
  "content": "Hello, how are you?"
}
```

**Response:** Server-Sent Events stream
```
data: {"content": "Hello", "done": false}
data: {"content": "! ", "done": false}
data: {"content": "", "done": true, "message_id": 5}
```

#### 5. End Conversation
```
POST /api/conversations/end_conversation/
```
Ends a conversation and generates summary.

**Request:**
```json
{
  "conversation_id": 1
}
```

#### 6. Query Past Conversations
```
POST /api/conversations/query_conversations/
```
Queries AI about past conversations using semantic search.

**Request:**
```json
{
  "query": "What did I discuss about travel?",
  "limit": 5
}
```

**Response:**
```json
{
  "answer": "Based on your past conversations...",
  "relevant_conversations": [
    {
      "id": 1,
      "title": "Planning a Trip to Japan",
      "relevance_score": 0.85,
      "excerpts": [...]
    }
  ]
}
```

## 🎨 UI Screenshots

### Chat Interface
The main chat interface provides a clean, modern experience similar to ChatGPT/Claude with:
- Real-time streaming responses
- Message history with timestamps
- Start new conversation and end conversation buttons
- Responsive design

### Conversations Dashboard
View all past conversations with:
- Search functionality
- Conversation metadata (date, message count, duration)
- Status indicators (active/ended)
- Click to view full conversation details

### Conversation Intelligence
Query your past conversations with natural language:
- Ask questions about previous discussions
- View AI-generated answers with relevant excerpts
- See relevance scores for matched conversations
- Clean, intuitive query interface

## 🏗️ Architecture

```
┌─────────────┐
│   React     │
│  Frontend   │
└──────┬──────┘
       │ HTTP/SSE
       ▼
┌─────────────┐
│   Django    │
│    REST     │
│   Framework │
└──────┬──────┘
       │
       ├──────────┐
       │          │
       ▼          ▼
┌──────────┐  ┌──────────┐
│PostgreSQL│  │LM Studio │
│ Database │  │   LLM    │
└──────────┘  └──────────┘
       │
       ▼
┌──────────┐
│Sentence │
│Transform│
│Embedding│
└──────────┘
```

### Data Flow

1. **Chat Flow:**
   - User sends message → Django API → LM Studio → Stream response → Frontend

2. **Conversation Storage:**
   - Messages stored in PostgreSQL with embeddings
   - Conversation metadata tracked (status, summary, duration)

3. **Query Flow:**
   - User query → Generate embedding → Semantic search → LM Studio context → Response

## 🧪 Testing

### Sample Conversations
The application includes sample data covering:
- Travel planning discussions
- Technical development topics
- Health and lifestyle conversations

Load sample data:
```bash
python manage.py load_sample_data
```

### Manual Testing
1. Start backend and frontend servers
2. Start LM Studio server
3. Navigate to `http://localhost:3000`
4. Create a new conversation and send messages
5. End conversation to generate summary
6. Query past conversations in Intelligence page

## 🔧 Configuration

### Environment Variables

**Backend (.env):**
```env
DB_NAME=ai_chat_portal
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
SECRET_KEY=your-secret-key
LM_STUDIO_BASE_URL=http://localhost:1234/v1
LM_STUDIO_API_KEY=lm-studio
```

**Frontend (.env):**
```env
REACT_APP_API_URL=http://localhost:8000/api
```

## 🚀 Deployment Considerations

### Production Checklist
- [ ] Set `DEBUG=False` in Django settings
- [ ] Configure proper `SECRET_KEY`
- [ ] Set up proper CORS origins
- [ ] Use production database (not SQLite)
- [ ] Configure static file serving
- [ ] Set up proper logging
- [ ] Use environment variables for secrets
- [ ] Configure HTTPS
- [ ] Set up monitoring and error tracking

## 📝 Notes

- **LM Studio**: The application uses LM Studio for local LLM hosting. Ensure it's running before using the chat feature.
- **Embeddings**: Uses sentence-transformers locally (no API costs)
- **pgvector**: Optional but recommended for better semantic search performance
- **Streaming**: Uses Server-Sent Events (SSE) for real-time response streaming

## 🐛 Troubleshooting

### Backend Issues
- **Database connection error**: Check PostgreSQL is running and credentials are correct
- **LM Studio connection error**: Ensure LM Studio server is running on port 1234
- **Import errors**: Ensure all dependencies are installed in virtual environment

### Frontend Issues
- **API connection error**: Check backend is running and CORS is configured
- **Streaming not working**: Check browser supports SSE and network allows streaming

## 📄 License

This project is created for assignment purposes.

## 👤 Author

Developed as a full-stack assignment demonstrating:
- Django REST Framework expertise
- React frontend development
- AI integration
- Real-time streaming implementation
- Semantic search capabilities
- Clean code architecture

---

**Note**: This application requires LM Studio to be running for AI functionality. For production use, consider using cloud-based LLM APIs (OpenAI, Claude, Gemini) with proper API key management.

