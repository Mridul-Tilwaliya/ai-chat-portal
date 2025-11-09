#!/bin/bash

# Setup script for AI Chat Portal Backend

echo "Setting up AI Chat Portal Backend..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "Please edit .env file with your database credentials"
fi

# Run migrations
echo "Running migrations..."
python manage.py migrate

# Ask about pgvector
read -p "Do you want to set up pgvector extension? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python manage.py setup_pgvector
fi

# Ask about sample data
read -p "Do you want to load sample data? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python manage.py load_sample_data
fi

echo "Setup complete!"
echo "Don't forget to:"
echo "1. Edit .env file with your database credentials"
echo "2. Start LM Studio server"
echo "3. Run: python manage.py runserver"

