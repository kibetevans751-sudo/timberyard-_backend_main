#!/bin/bash

# Timber Yard Backend Setup Script

echo "🌲 Starting Timber Yard Backend Setup..."

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "⬇️  Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p media/timber_images
mkdir -p media/profiles
mkdir -p media/chat_attachments
mkdir -p logs
mkdir -p static
mkdir -p staticfiles

# Check MongoDB connection
echo "🔍 Checking MongoDB..."
if ! command -v mongod &> /dev/null; then
    echo "⚠️  MongoDB is not installed. Please install MongoDB first."
    echo "Visit: https://docs.mongodb.com/manual/installation/"
else
    echo "✅ MongoDB found"
fi

# Run migrations
echo "🔄 Running migrations..."
python manage.py makemigrations
python manage.py migrate

# Create superuser prompt
echo ""
echo "👤 Create superuser account (admin):"
python manage.py createsuperuser

# Collect static files
echo "📦 Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 To start the server, run:"
echo "   python manage.py runserver"
echo ""
echo "📚 API Documentation:"
echo "   http://localhost:8000/swagger/"
echo "   http://localhost:8000/redoc/"
echo ""
echo "🔧 Admin Panel:"
echo "   http://localhost:8000/admin/"
echo ""
