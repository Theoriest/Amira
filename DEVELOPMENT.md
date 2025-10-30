# Amira Development Guide

## Table of Contents
1. [Getting Started](#getting-started)
2. [Project Structure](#project-structure)
3. [Database Models](#database-models)
4. [Coding Standards](#coding-standards)
5. [Testing](#testing)
6. [Debugging](#debugging)
7. [Common Issues](#common-issues)

## Getting Started

### Initial Setup

**Linux/macOS:**
```bash
chmod +x setup.sh
./setup.sh
```

**Windows (PowerShell):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\setup.ps1
```

**Docker:**
```bash
docker-compose up -d
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

### Activate Environment

**Linux/macOS:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
.\venv\Scripts\activate
```

## Project Structure

### Settings Structure
```
Amira/settings/
├── __init__.py          # Base settings imported by all
├── base.py              # Common settings for all environments
├── development.py       # Local development settings
├── staging.py           # Staging environment settings
└── production.py        # Production environment settings
```

### App Structure
```
app_name/
├── __init__.py
├── admin.py             # Admin interface customization
├── apps.py              # App configuration
├── forms.py             # Django forms
├── models.py            # Database models
├── tests.py             # Unit tests
├── urls.py              # URL routing
├── views.py             # View logic
├── context_processors.py # Template context processors
└── migrations/          # Database migrations
    ├── __init__.py
    └── 0001_initial.py
```

## Database Models

### Working with Models

**Create Model:**
```python
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Article(models.Model):
    title = models.CharField(max_length=200)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title
```

**Create Migration:**
```bash
python manage.py makemigrations app_name
python manage.py migrate
```

**Query Models:**
```bash
python manage.py shell

# In shell:
from Articles.models import Article
Article.objects.all()
Article.objects.filter(author__username='john')
Article.objects.get(id=1)
```

## Coding Standards

### Python Code Style

We follow **PEP 8** with these tools:
- **black** - Code formatter
- **isort** - Import sorter
- **flake8** - Style checker

### Format Code

```bash
make format
# Or individually:
black .
isort .
```

### Naming Conventions

```python
# Models
class BlogPost(models.Model):
    pass

# Functions/Methods
def get_user_articles():
    pass

# Constants
MAX_UPLOAD_SIZE = 52428800

# Variables
user_count = 10
is_active = True
```

### Imports Organization

```python
# 1. Standard library
import os
import sys
from pathlib import Path

# 2. Third-party
from django.db import models
from django.contrib.auth import get_user_model

# 3. Local imports
from .models import Article
from .forms import ArticleForm
```

### Docstrings

```python
"""
Module docstring describing the module's purpose.
"""

def example_function():
    """
    Brief description.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2
    
    Returns:
        Description of return value
    
    Raises:
        ValueError: When something goes wrong
    """
    pass


class ExampleClass:
    """Brief class description."""
    
    def method(self):
        """Brief method description."""
        pass
```

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest user/tests.py

# Run specific test
pytest user/tests.py::CustomUserModelTest::test_user_creation

# Run with coverage
pytest --cov=. --cov-report=html
```

### Writing Tests

```python
import pytest
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
class TestUserModel:
    """Test CustomUser model."""
    
    def test_user_creation(self):
        """Test creating a user."""
        user = User.objects.create_user(
            username='test',
            email='test@example.com',
            password='testpass123'
        )
        assert user.username == 'test'
        assert user.is_active is True

@pytest.fixture
def sample_user(db):
    """Fixture providing a test user."""
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123'
    )

@pytest.mark.django_db
def test_user_profile(sample_user):
    """Test user profile."""
    assert sample_user.get_full_name() == ''
```

### Test Markers

```python
# Slow tests
@pytest.mark.slow
def test_slow_operation():
    pass

# Integration tests
@pytest.mark.integration
def test_user_creation_and_login():
    pass

# Authentication tests
@pytest.mark.authentication
def test_login():
    pass
```

## Debugging

### Django Shell

```bash
python manage.py shell

# Query database
from Articles.models import Article
articles = Article.objects.all()
print(articles)

# Test logic
from user.forms import UserProfileForm
form = UserProfileForm()
```

### Print Debugging

```python
# In code
print("Debug info:", variable)

# Check object details
import pprint
pprint.pprint(object_dict)
```

### Django Debug Toolbar

Enable in development with `DEBUG=True`:
```python
# Settings include django-debug-toolbar
INSTALLED_APPS += ['debug_toolbar']
MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware']
```

### Logging

```python
import logging

logger = logging.getLogger(__name__)

# In code
logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical message")
```

View logs:
```bash
tail -f logs/amira.log
```

## Common Issues

### Issue: "ModuleNotFoundError: No module named 'django'"

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Linux/macOS
.\venv\Scripts\activate   # Windows

# Install requirements
pip install -r requirements.txt
```

### Issue: "No such table: user_customuser"

**Solution:**
```bash
# Run migrations
python manage.py migrate
```

### Issue: "port 8000 already in use"

**Solution:**
```bash
# Kill process using port 8000
lsof -ti:8000 | xargs kill -9  # Linux/macOS
netstat -ano | findstr :8000   # Windows (identify PID, then: taskkill /PID <PID> /F)

# Or use different port
python manage.py runserver 8001
```

### Issue: "Permission denied" on setup.sh

**Solution:**
```bash
chmod +x setup.sh
./setup.sh
```

### Issue: Static files not loading

**Solution:**
```bash
# Collect static files
python manage.py collectstatic --clear --noinput

# In development, ensure DEBUG=True in settings
```

### Issue: Database migration conflicts

**Solution:**
```bash
# Show migration status
python manage.py showmigrations

# Undo recent migration
python manage.py migrate app_name 0001

# Create new migration
python manage.py makemigrations
python manage.py migrate
```

## Environment Variables

Create `.env` file:
```bash
cp .env.example .env
```

Key variables:
- `DEBUG` - Enable debug mode (True/False)
- `DJANGO_SETTINGS_MODULE` - Settings module path
- `SECRET_KEY` - Django secret key
- `ALLOWED_HOSTS` - Comma-separated allowed hosts
- `DATABASE_URL` - Database connection string (optional)
- `REDIS_URL` - Redis connection string (optional)

## Performance Tips

### Query Optimization
```python
# Use select_related for ForeignKey
articles = Article.objects.select_related('author')

# Use prefetch_related for ManyToMany
articles = Article.objects.prefetch_related('categories')

# Use only() for specific fields
articles = Article.objects.only('title', 'author')
```

### Caching
```python
from django.views.decorators.cache import cache_page
from django.core.cache import cache

# Cache view for 5 minutes
@cache_page(60 * 5)
def article_list(request):
    pass

# Cache data
cache.set('key', value, 60)  # 60 seconds
cached_value = cache.get('key')
```

## Additional Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Redis Documentation](https://redis.io/docs/)
- [Pytest Documentation](https://docs.pytest.org/)

---

**Last Updated**: October 30, 2025
**Maintained by**: Development Team
