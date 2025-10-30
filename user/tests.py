"""
Tests for user authentication and profile management.
"""

import pytest
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

User = get_user_model()


class CustomUserModelTest(TestCase):
    """Test CustomUser model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='securepassword123',
            first_name='Test',
            last_name='User'
        )
    
    def test_user_creation(self):
        """Test that a user is created correctly."""
        self.assertTrue(User.objects.filter(username='testuser').exists())
    
    def test_get_full_name(self):
        """Test get_full_name method."""
        self.assertEqual(self.user.get_full_name(), 'Test User')
    
    def test_is_journalist(self):
        """Test is_journalist method."""
        self.assertFalse(self.user.is_journalist())
        self.user.user_role = 'journalist'
        self.assertTrue(self.user.is_journalist())
    
    def test_is_author(self):
        """Test is_author method."""
        self.assertFalse(self.user.is_author())
        self.user.user_role = 'author'
        self.assertTrue(self.user.is_author())


class UserAuthenticationTest(TestCase):
    """Test user authentication views."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='securepassword123'
        )
    
    def test_register_page_accessible(self):
        """Test register page is accessible."""
        response = self.client.get(reverse('user:register'))
        self.assertEqual(response.status_code, 200)
    
    def test_login_page_accessible(self):
        """Test login page is accessible."""
        response = self.client.get(reverse('user:login'))
        self.assertEqual(response.status_code, 200)
    
    def test_login_successful(self):
        """Test successful login."""
        response = self.client.post(reverse('user:login'), {
            'username': 'testuser',
            'password': 'securepassword123'
        }, follow=True)
        self.assertEqual(response.status_code, 200)
    
    def test_login_failed_invalid_credentials(self):
        """Test login with invalid credentials."""
        response = self.client.post(reverse('user:login'), {
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')
    
    def test_logout(self):
        """Test logout functionality."""
        self.client.login(username='testuser', password='securepassword123')
        response = self.client.get(reverse('user:logout'), follow=True)
        self.assertEqual(response.status_code, 200)
