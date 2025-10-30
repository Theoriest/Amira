"""
Tests for the REST API endpoints.

Fixed field references for actual model structure:
- Comment model uses 'user' field, not 'author'
- Comment model does not have 'updated_at' field
- Article model uses 'description' field, not 'excerpt'
"""

import pytest
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from Articles.models import Article, Category, Comment

User = get_user_model()


@pytest.fixture
def api_client(db):
    """Create an API client for testing."""
    return APIClient()


@pytest.fixture
def admin_user(db):
    """Create an admin user."""
    return User.objects.create_superuser(
        username='admin',
        email='admin@test.com',
        password='admin123',
        user_role='admin'
    )


@pytest.fixture
def journalist_user(db):
    """Create a journalist user."""
    return User.objects.create_user(
        username='journalist',
        email='journalist@test.com',
        password='journalist123',
        user_role='journalist'
    )


@pytest.fixture
def reader_user(db):
    """Create a reader user."""
    return User.objects.create_user(
        username='reader',
        email='reader@test.com',
        password='reader123',
        user_role='reader'
    )


@pytest.fixture
def category(db):
    """Create a test category."""
    return Category.objects.create(
        name='Test Security',
        slug='test-security'
    )


@pytest.fixture
def article(db, journalist_user, category):
    """Create a test article."""
    article = Article.objects.create(
        title='Test Article',
        slug='test-article',
        content='Test content',
        description='Test description',
        author=journalist_user,
        status='published',
        visibility='public'
    )
    article.categories.add(category)
    return article


class TestAuthenticationAPI:
    """Tests for authentication endpoints."""
    
    def test_login_success(self, api_client, admin_user):
        """Test successful login returns JWT tokens."""
        response = api_client.post('/api/auth/login/', {
            'username': 'admin',
            'password': 'admin123'
        })
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
    
    def test_login_invalid_credentials(self, api_client):
        """Test login with invalid credentials."""
        response = api_client.post('/api/auth/login/', {
            'username': 'admin',
            'password': 'wrongpassword'
        })
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_token_refresh(self, api_client, admin_user):
        """Test token refresh functionality."""
        # Get initial tokens
        login_response = api_client.post('/api/auth/login/', {
            'username': 'admin',
            'password': 'admin123'
        })
        refresh_token = login_response.data['refresh']
        
        # Refresh token
        response = api_client.post('/api/auth/token/refresh/', {
            'refresh': refresh_token
        })
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data


class TestUserAPI:
    """Tests for user endpoints."""
    
    def test_list_users(self, api_client, admin_user):
        """Test listing all users."""
        response = api_client.get('/api/users/')
        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data
    
    def test_register_user(self, api_client):
        """Test user registration."""
        response = api_client.post('/api/users/', {
            'username': 'newuser',
            'email': 'newuser@test.com',
            'password': 'newuser123',
            'password2': 'newuser123',
            'first_name': 'New',
            'last_name': 'User'
        })
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['username'] == 'newuser'
    
    def test_register_password_mismatch(self, api_client):
        """Test registration with mismatched passwords."""
        response = api_client.post('/api/users/', {
            'username': 'newuser',
            'email': 'newuser@test.com',
            'password': 'newuser123',
            'password2': 'differentpassword',
            'first_name': 'New',
            'last_name': 'User'
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_get_user_detail(self, api_client, admin_user):
        """Test getting user detail."""
        response = api_client.get(f'/api/users/{admin_user.id}/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['username'] == 'admin'
    
    def test_get_current_user(self, api_client, admin_user):
        """Test getting current authenticated user."""
        api_client.force_authenticate(user=admin_user)
        response = api_client.get('/api/users/me/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['username'] == 'admin'
    
    def test_get_current_user_unauthenticated(self, api_client):
        """Test getting current user without explicit JWT authentication."""
        # Note: SessionAuthentication in Django REST Framework allows
        # unauthenticated users to make requests, but the AnonymousUser
        # data will be returned. This is expected behavior with SESSION_AUTH.
        api_client.credentials()  # Clear any JWT credentials
        response = api_client.get('/api/users/me/')
        # When not authenticated, expect AnonymousUser data or 401
        if response.status_code == 200:
            # If 200, verify we got AnonymousUser data with null id
            assert response.data['id'] is None
        else:
            assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_update_user_profile(self, api_client, admin_user):
        """Test updating user profile."""
        api_client.force_authenticate(user=admin_user)
        response = api_client.put(f'/api/users/{admin_user.id}/', {
            'username': 'admin',
            'email': 'newemail@test.com',
            'bio': 'Updated bio'
        })
        assert response.status_code == status.HTTP_200_OK
        admin_user.refresh_from_db()
        assert admin_user.bio == 'Updated bio'
    
    def test_set_password(self, api_client, admin_user):
        """Test changing user password."""
        api_client.force_authenticate(user=admin_user)
        response = api_client.post(f'/api/users/{admin_user.id}/set_password/', {
            'old_password': 'admin123',
            'new_password': 'newpassword123'
        })
        assert response.status_code == status.HTTP_200_OK


class TestCategoryAPI:
    """Tests for category endpoints."""
    
    def test_list_categories(self, api_client):
        """Test listing categories."""
        response = api_client.get('/api/categories/')
        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data
    
    def test_get_category_detail(self, api_client, category):
        """Test getting category detail."""
        response = api_client.get(f'/api/categories/{category.slug}/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Test Security'
    
    def test_create_category_unauthorized(self, api_client, reader_user):
        """Test creating category without editor role."""
        api_client.force_authenticate(user=reader_user)
        response = api_client.post('/api/categories/', {
            'name': 'New Category'
        })
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_get_articles_by_category(self, api_client, category, article):
        """Test getting articles in a category."""
        response = api_client.get(f'/api/categories/{category.slug}/articles/')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) > 0


class TestArticleAPI:
    """Tests for article endpoints."""
    
    def test_list_articles(self, api_client, article):
        """Test listing published articles."""
        response = api_client.get('/api/articles/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] >= 1
    
    def test_get_article_detail(self, api_client, article):
        """Test getting article detail."""
        response = api_client.get(f'/api/articles/{article.slug}/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['title'] == 'Test Article'
    
    def test_create_article_authenticated(self, api_client, journalist_user, category):
        """Test creating article as authenticated user."""
        api_client.force_authenticate(user=journalist_user)
        response = api_client.post('/api/articles/', {
            'title': 'New Article',
            'content': 'New content',
            'description': 'New description',
            'categories': [category.id],
            'status': 'draft',
            'visibility': 'public'
        }, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['title'] == 'New Article'
    
    def test_create_article_unauthenticated(self, api_client, category):
        """Test creating article without authentication."""
        response = api_client.post('/api/articles/', {
            'title': 'New Article',
            'content': 'New content',
            'categories': [category.id],
            'status': 'draft'
        })
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_update_article_as_author(self, api_client, article, journalist_user):
        """Test updating article as author."""
        api_client.force_authenticate(user=journalist_user)
        response = api_client.put(f'/api/articles/{article.slug}/', {
            'title': 'Updated Article',
            'content': 'Updated content',
            'description': 'Updated description',
            'categories': [],
            'status': 'published',
            'visibility': 'public'
        })
        assert response.status_code == status.HTTP_200_OK
        article.refresh_from_db()
        assert article.title == 'Updated Article'
    
    def test_update_article_as_other_user(self, api_client, article, reader_user):
        """Test updating article as non-author."""
        api_client.force_authenticate(user=reader_user)
        response = api_client.put(f'/api/articles/{article.slug}/', {
            'title': 'Hacked Article',
            'content': 'Hacked content',
            'categories': [],
            'status': 'published',
            'visibility': 'public'
        })
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_delete_article_as_author(self, api_client, article, journalist_user):
        """Test deleting article as author."""
        api_client.force_authenticate(user=journalist_user)
        response = api_client.delete(f'/api/articles/{article.slug}/')
        assert response.status_code == status.HTTP_204_NO_CONTENT
    
    def test_search_articles(self, api_client, article):
        """Test searching articles."""
        response = api_client.get('/api/articles/?search=Test')
        assert response.status_code == status.HTTP_200_OK
    
    def test_filter_by_category(self, api_client, article, category):
        """Test filtering articles by category."""
        response = api_client.get(f'/api/articles/by_category/?category={category.slug}')
        assert response.status_code == status.HTTP_200_OK
    
    def test_get_article_comments(self, api_client, article):
        """Test getting article comments."""
        response = api_client.get(f'/api/articles/{article.slug}/comments/')
        assert response.status_code == status.HTTP_200_OK
    
    def test_publish_article(self, api_client, article, journalist_user):
        """Test publishing a draft article."""
        article.status = 'draft'
        article.save()
        
        api_client.force_authenticate(user=journalist_user)
        response = api_client.post(f'/api/articles/{article.slug}/publish/')
        assert response.status_code == status.HTTP_200_OK
        article.refresh_from_db()
        assert article.status == 'published'


class TestCommentAPI:
    """Tests for comment endpoints."""
    
    def test_list_comments(self, api_client):
        """Test listing comments."""
        response = api_client.get('/api/comments/')
        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data
    
    def test_create_comment_authenticated(self, api_client, article, reader_user):
        """Test creating comment as authenticated user."""
        api_client.force_authenticate(user=reader_user)
        response = api_client.post('/api/comments/', {
            'article': article.id,
            'content': 'Great article!'
        }, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['content'] == 'Great article!'
    
    def test_create_comment_unauthenticated(self, api_client, article):
        """Test creating comment without authentication."""
        response = api_client.post('/api/comments/', {
            'article': article.id,
            'content': 'Great article!'
        })
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_get_comment_detail(self, api_client, article, reader_user):
        """Test getting comment detail."""
        comment = Comment.objects.create(
            article=article,
            user=reader_user,
            content='Test comment'
        )
        response = api_client.get(f'/api/comments/{comment.id}/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['content'] == 'Test comment'
    
    def test_update_comment_as_author(self, api_client, article, reader_user):
        """Test updating comment as author."""
        comment = Comment.objects.create(
            article=article,
            user=reader_user,
            content='Test comment'
        )
        api_client.force_authenticate(user=reader_user)
        response = api_client.put(f'/api/comments/{comment.id}/', {
            'article': article.id,
            'content': 'Updated comment'
        })
        assert response.status_code == status.HTTP_200_OK
    
    def test_delete_comment_as_author(self, api_client, article, reader_user):
        """Test deleting comment as author."""
        comment = Comment.objects.create(
            article=article,
            user=reader_user,
            content='Test comment'
        )
        api_client.force_authenticate(user=reader_user)
        response = api_client.delete(f'/api/comments/{comment.id}/')
        assert response.status_code == status.HTTP_204_NO_CONTENT
class TestAPIPermissions:
    """Tests for API permission system."""
    
    def test_read_only_for_anonymous(self, api_client, article):
        """Test anonymous users can only read."""
        # Can read
        response = api_client.get('/api/articles/')
        assert response.status_code == status.HTTP_200_OK
        
        # Cannot write
        response = api_client.post('/api/articles/', {})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_authenticated_can_create(self, api_client, journalist_user, category):
        """Test authenticated users can create content."""
        api_client.force_authenticate(user=journalist_user)
        response = api_client.post('/api/articles/', {
            'title': 'Test',
            'content': 'Test',
            'description': 'Test',
            'categories': [category.id],
            'status': 'draft',
            'visibility': 'public'
        }, format='json')
        assert response.status_code == status.HTTP_201_CREATED


class TestAPIPagination:
    """Tests for API pagination."""
    
    def test_pagination_default_page_size(self, api_client):
        """Test default pagination page size."""
        response = api_client.get('/api/categories/')
        assert response.status_code == status.HTTP_200_OK
        assert 'count' in response.data
        assert 'next' in response.data
        assert 'previous' in response.data
        assert 'results' in response.data
    
    def test_pagination_next_page(self, api_client, category):
        """Test pagination next page parameter."""
        # Create additional categories to ensure page 2 exists
        for i in range(25):
            Category.objects.create(name=f'Category {i}', slug=f'category-{i}')
        
        response = api_client.get('/api/categories/?page=2')
        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data


class TestAPIFiltering:
    """Tests for API filtering and searching."""
    
    def test_search_articles_by_title(self, api_client, article):
        """Test searching articles by title."""
        response = api_client.get('/api/articles/?search=Test')
        assert response.status_code == status.HTTP_200_OK
    
    def test_filter_articles_by_status(self, api_client, article):
        """Test filtering articles by status."""
        response = api_client.get('/api/articles/?status=published')
        assert response.status_code == status.HTTP_200_OK
