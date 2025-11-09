# API Documentation

## Base URL
```
http://localhost:8000/api
```

## Authentication
Currently, the API uses session-based authentication. For single-user setup, no authentication headers are required.

## Endpoints

### 1. List All Conversations

**Endpoint:** `GET /api/conversations/`

**Description:** Retrieve all conversations with basic metadata.

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "title": "Planning a Trip to Japan",
    "status": "ended",
    "summary": "Discussed travel plans to Japan...",
    "created_at": "2024-10-15T10:00:00Z",
    "updated_at": "2024-10-15T10:30:00Z",
    "ended_at": "2024-10-15T10:30:00Z",
    "message_count": 8,
    "duration_seconds": 1800
  }
]
```

---

### 2. Get Conversation Detail

**Endpoint:** `GET /api/conversations/{id}/`

**Description:** Retrieve a specific conversation with full message history.

**Parameters:**
- `id` (path, integer, required): Conversation ID

**Response:** `200 OK`
```json
{
  "id": 1,
  "title": "Planning a Trip to Japan",
  "status": "ended",
  "summary": "Discussed travel plans...",
  "created_at": "2024-10-15T10:00:00Z",
  "updated_at": "2024-10-15T10:30:00Z",
  "ended_at": "2024-10-15T10:30:00Z",
  "message_count": 8,
  "duration_seconds": 1800,
  "messages": [
    {
      "id": 1,
      "content": "I'm planning a trip to Japan...",
      "sender": "user",
      "created_at": "2024-10-15T10:00:00Z"
    },
    {
      "id": 2,
      "content": "The best times to visit Japan...",
      "sender": "ai",
      "created_at": "2024-10-15T10:01:00Z"
    }
  ]
}
```

**Error Response:** `404 Not Found`
```json
{
  "error": "Conversation not found"
}
```

---

### 3. Create Conversation

**Endpoint:** `POST /api/conversations/create_conversation/`

**Description:** Create a new conversation.

**Request Body:**
```json
{
  "title": "New Conversation"  // Optional, string
}
```

**Response:** `201 Created`
```json
{
  "id": 5,
  "title": "New Conversation",
  "status": "active",
  "summary": "",
  "created_at": "2024-11-01T12:00:00Z",
  "updated_at": "2024-11-01T12:00:00Z",
  "ended_at": null,
  "message_count": 0,
  "duration_seconds": null
}
```

---

### 4. Send Message (Streaming)

**Endpoint:** `POST /api/conversations/send_message/`

**Description:** Send a message in a conversation and receive streaming AI response via Server-Sent Events (SSE).

**Request Body:**
```json
{
  "conversation_id": 1,  // Required, integer
  "content": "Hello, how are you?"  // Required, string
}
```

**Response:** `200 OK` (Server-Sent Events stream)
```
Content-Type: text/event-stream

data: {"content": "Hello", "done": false}

data: {"content": "! ", "done": false}

data: {"content": "How", "done": false}

data: {"content": " can", "done": false}

data: {"content": " I", "done": false}

data: {"content": " help", "done": false}

data: {"content": " you", "done": false}

data: {"content": " today", "done": false}

data: {"content": "?", "done": false}

data: {"content": "", "done": true, "message_id": 10}

```

**Event Format:**
- Each event is a JSON object with:
  - `content` (string): Token chunk from AI response
  - `done` (boolean): Whether streaming is complete
  - `message_id` (integer, optional): ID of saved AI message (only in final event)

**Error Response:** `400 Bad Request`
```json
{
  "conversation_id": ["This field is required."],
  "content": ["This field is required."]
}
```

**Error Response:** `404 Not Found`
```json
{
  "error": "Conversation not found"
}
```

---

### 5. End Conversation

**Endpoint:** `POST /api/conversations/end_conversation/`

**Description:** End a conversation and generate AI summary.

**Request Body:**
```json
{
  "conversation_id": 1  // Required, integer
}
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "title": "Planning a Trip to Japan",
  "status": "ended",
  "summary": "This conversation discussed travel plans to Japan, including best times to visit, must-see destinations, budget considerations, and cultural tips.",
  "created_at": "2024-10-15T10:00:00Z",
  "updated_at": "2024-10-15T10:30:00Z",
  "ended_at": "2024-10-15T10:30:00Z",
  "message_count": 8,
  "duration_seconds": 1800,
  "messages": [...]
}
```

**Error Response:** `400 Bad Request`
```json
{
  "error": "Conversation already ended"
}
```

---

### 6. Query Past Conversations

**Endpoint:** `POST /api/conversations/query_conversations/`

**Description:** Query AI about past conversations using semantic search.

**Request Body:**
```json
{
  "query": "What did I discuss about travel?",  // Required, string
  "limit": 5  // Optional, integer (1-20), default: 5
}
```

**Response:** `200 OK`
```json
{
  "answer": "Based on your past conversations, you discussed planning a trip to Japan. Topics included the best time to visit (spring and autumn), must-see destinations like Tokyo and Kyoto, budget considerations for a 2-week trip ($3,000-$5,000), and cultural tips such as bowing, removing shoes indoors, and carrying cash.",
  "relevant_conversations": [
    {
      "id": 1,
      "title": "Planning a Trip to Japan",
      "date": "2024-10-15T10:00:00Z",
      "relevance_score": 0.85,
      "excerpts": [
        {
          "content": "I'm planning a trip to Japan. What's the best time to visit?",
          "sender": "user",
          "similarity": 0.82
        },
        {
          "content": "The best times to visit Japan are during spring (March to May) for cherry blossoms...",
          "sender": "ai",
          "similarity": 0.78
        }
      ]
    }
  ]
}
```

**Error Response:** `400 Bad Request`
```json
{
  "query": ["This field is required."]
}
```

---

## Data Models

### Conversation
```json
{
  "id": 1,
  "title": "string",
  "status": "active" | "ended",
  "summary": "string",
  "created_at": "ISO 8601 datetime",
  "updated_at": "ISO 8601 datetime",
  "ended_at": "ISO 8601 datetime | null",
  "message_count": 0,
  "duration_seconds": 1800
}
```

### Message
```json
{
  "id": 1,
  "content": "string",
  "sender": "user" | "ai",
  "created_at": "ISO 8601 datetime"
}
```

---

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200 OK`: Successful request
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request data
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Error responses follow this format:
```json
{
  "error": "Error message"
}
```

Or for validation errors:
```json
{
  "field_name": ["Error message"]
}
```

---

## Rate Limiting

Currently, no rate limiting is implemented. For production, consider implementing rate limiting based on your requirements.

---

## CORS

CORS is configured to allow requests from:
- `http://localhost:3000`
- `http://127.0.0.1:3000`

For production, update `CORS_ALLOWED_ORIGINS` in Django settings.

---

## Notes

1. **Streaming Responses**: The send message endpoint uses Server-Sent Events (SSE) for real-time streaming. Ensure your client supports SSE.

2. **Embeddings**: Messages are automatically embedded when created for semantic search. This may add slight latency to message creation.

3. **Conversation Status**: Only conversations with status "ended" are included in query results.

4. **Semantic Search**: The query endpoint uses cosine similarity on embeddings to find relevant conversations. Relevance threshold is 0.3.

5. **LM Studio**: Ensure LM Studio is running on `http://localhost:1234` for AI features to work.

