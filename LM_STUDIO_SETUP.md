# LM Studio Setup Guide

## Error: "Connection error" or "LM Studio is not running"

This error means the backend cannot connect to LM Studio. Follow these steps:

### Step 1: Download and Install LM Studio

1. Go to https://lmstudio.ai/
2. Download LM Studio for Windows
3. Install it

### Step 2: Download a Model

1. Open LM Studio
2. Click on the **"Search"** tab
3. Search for a model (recommended):
   - **Llama 2 7B** (smaller, faster)
   - **Mistral 7B** (good balance)
   - **Llama 3 8B** (newer, better quality)
4. Click **Download** on the model you want
5. Wait for download to complete

### Step 3: Load the Model

1. Go to the **"Chat"** or **"Models"** tab
2. Find your downloaded model
3. Click **Load** or select it

### Step 4: Start the Local Server

1. Go to the **"Local Server"** tab (left sidebar)
2. Make sure the server settings are:
   - **Port**: `1234` (default)
   - **Host**: `localhost`
3. Click **"Start Server"** button
4. You should see: "Server running on http://localhost:1234"

### Step 5: Verify Connection

The backend should now be able to connect. Try sending a message in the chat interface.

## Troubleshooting

### Port 1234 Already in Use
- Change the port in LM Studio to something else (e.g., 1235)
- Update `backend/.env` file:
  ```
  LM_STUDIO_BASE_URL=http://localhost:1235/v1
  ```
- Restart the backend server

### Model Not Loading
- Make sure you have enough RAM (7B models need ~8GB RAM)
- Try a smaller model
- Check LM Studio console for errors

### Still Getting Connection Error
1. Check if LM Studio server is actually running (green indicator)
2. Verify the URL in `backend/.env` matches LM Studio settings
3. Try restarting both LM Studio and the backend server
4. Check Windows Firewall isn't blocking the connection

## Alternative: Use OpenAI API (Paid)

If you don't want to use LM Studio, you can use OpenAI API:

1. Get an API key from https://platform.openai.com/
2. Update `backend/.env`:
   ```
   LM_STUDIO_BASE_URL=https://api.openai.com/v1
   LM_STUDIO_API_KEY=sk-your-api-key-here
   ```
3. Update `backend/chat/ai_service.py` to use a model name like `gpt-3.5-turbo`

## Quick Test

Once LM Studio is running, test the connection:
```powershell
curl http://localhost:1234/v1/models
```

You should see a JSON response with available models.

