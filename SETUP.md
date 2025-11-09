# Quick Setup Guide

## Prerequisites Checklist

- [ ] Python 3.8+ installed
- [ ] Node.js 16+ installed
- [ ] PostgreSQL installed and running
- [ ] LM Studio installed

## Step-by-Step Setup

### 1. Database Setup

```bash
# Create PostgreSQL database
createdb ai_chat_portal

# Or using psql
psql -U postgres
CREATE DATABASE ai_chat_portal;
\q
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your database credentials

# Run migrations
python manage.py migrate

# (Optional) Set up pgvector extension
python manage.py setup_pgvector

# (Optional) Load sample data
python manage.py load_sample_data

# Start server
python manage.py runserver
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# (Optional) Create .env file
echo "REACT_APP_API_URL=http://localhost:8000/api" > .env

# Start development server
npm start
```

### 4. LM Studio Setup

1. Open LM Studio
2. Download a model (e.g., Llama 2 7B or Mistral 7B)
3. Go to "Local Server" tab
4. Click "Start Server"
5. Verify it's running on `http://localhost:1234`

### 5. Verify Installation

1. Backend: http://localhost:8000/api/conversations/
2. Frontend: http://localhost:3000
3. LM Studio: http://localhost:1234

## Troubleshooting

### Database Connection Error
- Check PostgreSQL is running: `pg_isready`
- Verify credentials in `.env`
- Ensure database exists

### LM Studio Connection Error
- Check LM Studio server is running
- Verify URL in settings: `http://localhost:1234/v1`
- Try restarting LM Studio server

### Frontend Can't Connect to Backend
- Check backend is running on port 8000
- Verify CORS settings in `config/settings.py`
- Check `REACT_APP_API_URL` in frontend `.env`

### Import Errors
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version`

## Next Steps

1. Start a new conversation in the chat interface
2. Send some messages
3. End the conversation to see summary generation
4. Try querying past conversations in the Intelligence page

