@echo off
REM Setup script for AI Chat Portal Backend (Windows)

echo Setting up AI Chat Portal Backend...

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check if .env exists
if not exist ".env" (
    echo Creating .env file from .env.example...
    copy .env.example .env
    echo Please edit .env file with your database credentials
)

REM Run migrations
echo Running migrations...
python manage.py migrate

REM Ask about pgvector
set /p pgvector="Do you want to set up pgvector extension? (y/n): "
if /i "%pgvector%"=="y" (
    python manage.py setup_pgvector
)

REM Ask about sample data
set /p sampledata="Do you want to load sample data? (y/n): "
if /i "%sampledata%"=="y" (
    python manage.py load_sample_data
)

echo Setup complete!
echo Don't forget to:
echo 1. Edit .env file with your database credentials
echo 2. Start LM Studio server
echo 3. Run: python manage.py runserver

pause

