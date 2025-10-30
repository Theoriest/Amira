"""
Pytest configuration and fixtures.
"""

import os
import django
from django.conf import settings

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Amira.settings.development')
django.setup()

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from factory import Faker
from factory.django import DjangoModelFactory

User = get_user_model()


class UserFactory(DjangoModelFactory):
    """Factory for creating test users."""
    
    class Meta:
        model = User
    
    username = Faker('username')
    email = Faker('email')
    first_name = Faker('first_name')
    last_name = Faker('last_name')
    user_role = 'reader'
    is_verified = True
    is_active = True
    
    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        """Override the default _create to use create_user method."""
        password = kwargs.pop('password', 'testpassword123')
        obj = model_class.objects.create_user(*args, **kwargs)
        obj.set_password(password)
        obj.save()
        return obj


@pytest.fixture
def user():
    """Create a test user."""
    return UserFactory()


@pytest.fixture
def journalist_user():
    """Create a test journalist user."""
    return UserFactory(user_role='journalist')


@pytest.fixture
def author_user():
    """Create a test author user."""
    return UserFactory(user_role='author')


@pytest.fixture
def editor_user():
    """Create a test editor user."""
    return UserFactory(user_role='editor')


@pytest.fixture
def admin_user():
    """Create a test admin user."""
    user = UserFactory(user_role='admin', is_staff=True, is_superuser=True)
    return user


@pytest.fixture
def client():
    """Return a test client."""
    return Client()


@pytest.fixture
def authenticated_client(client, user):
    """Return an authenticated test client."""
    client.force_login(user)
    return client


@pytest.fixture
def journalist_client(client, journalist_user):
    """Return a test client authenticated as journalist."""
    client.force_login(journalist_user)
    return client


@pytest.fixture
def author_client(client, author_user):
    """Return a test client authenticated as author."""
    client.force_login(author_user)
    return client


@pytest.fixture
def editor_client(client, editor_user):
    """Return a test client authenticated as editor."""
    client.force_login(editor_user)
    return client


@pytest.fixture
def admin_client(client, admin_user):
    """Return a test client authenticated as admin."""
    client.force_login(admin_user)
    return client


@pytest.fixture
def multiple_users(db):
    """Create multiple test users."""
    return {
        'readers': [UserFactory(user_role='reader') for _ in range(3)],
        'journalists': [UserFactory(user_role='journalist') for _ in range(2)],
        'authors': [UserFactory(user_role='author') for _ in range(2)],
        'editors': [UserFactory(user_role='editor') for _ in range(1)],
    }


# Pytest markers
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line('markers', 'slow: marks tests as slow')
    config.addinivalue_line('markers', 'integration: marks tests as integration tests')
    config.addinivalue_line('markers', 'unit: marks tests as unit tests')
    config.addinivalue_line('markers', 'authentication: marks tests related to authentication')
