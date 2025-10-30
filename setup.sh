#!/bin/bash
# Script to set up the development environment

set -e

echo "🚀 Setting up Amira Development Environment..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+"
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install requirements
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create .env file if not exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your local configuration"
fi

# Run migrations
echo "🗄️  Running migrations..."
python manage.py migrate

# Create superuser prompt
echo ""
echo "👤 Create superuser account (optional)?"
read -p "Do you want to create a superuser? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python manage.py createsuperuser
fi

# Collect static files
echo "📂 Collecting static files..."
python manage.py collectstatic --noinput || true

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p logs media staticfiles

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start the development server, run:"
echo "  source venv/bin/activate"
echo "  python manage.py runserver"
echo ""
echo "Access the application at: http://localhost:8000"
echo "Access admin at: http://localhost:8000/admin"
