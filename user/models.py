"""
User models for Amira platform.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import URLValidator
from django.utils import timezone
import uuid


class CustomUser(AbstractUser):
    """
    Extended User model with additional fields for Amira platform.
    
    Roles:
    - admin: Platform administrator
    - journalist: Investigative journalist
    - author: Book author
    - editor: Content editor/moderator
    - reader: Regular reader
    """
    
    USER_ROLE_CHOICES = (
        ('reader', 'Reader'),
        ('journalist', 'Journalist'),
        ('author', 'Author'),
        ('editor', 'Editor'),
        ('admin', 'Administrator'),
    )
    
    # Profile Information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    bio = models.TextField(max_length=500, blank=True, default='', help_text='Short biography')
    avatar = models.ImageField(
        upload_to='avatars/%Y/%m/%d/',
        null=True,
        blank=True,
        help_text='User profile picture'
    )
    
    # Role and Permissions
    user_role = models.CharField(
        max_length=20,
        choices=USER_ROLE_CHOICES,
        default='reader',
        help_text='User role on the platform'
    )
    
    # Verification and Status
    is_verified = models.BooleanField(
        default=False,
        help_text='Email verified status'
    )
    is_active = models.BooleanField(
        default=True,
        help_text='User account active status'
    )
    is_suspended = models.BooleanField(
        default=False,
        help_text='Account suspended status'
    )
    
    # Social Links
    website = models.URLField(
        blank=True,
        default='',
        help_text='Personal website URL'
    )
    twitter = models.CharField(
        max_length=100,
        blank=True,
        default='',
        help_text='Twitter handle'
    )
    linkedin = models.URLField(
        blank=True,
        default='',
        help_text='LinkedIn profile URL'
    )
    
    # Metadata
    date_of_birth = models.DateField(null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True, default='')
    location = models.CharField(max_length=255, blank=True, default='', help_text='User location')
    
    # Account Status
    date_joined = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    # Preferences
    receive_notifications = models.BooleanField(
        default=True,
        help_text='Receive email notifications'
    )
    receive_newsletter = models.BooleanField(
        default=True,
        help_text='Receive newsletter'
    )
    
    # Privacy Settings
    profile_visibility = models.CharField(
        max_length=20,
        choices=(
            ('public', 'Public'),
            ('private', 'Private'),
        ),
        default='public',
        help_text='Profile visibility'
    )
    
    class Meta:
        ordering = ['-date_joined']
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['user_role']),
            models.Index(fields=['is_verified']),
            models.Index(fields=['is_active']),
            models.Index(fields=['-date_joined']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name() or self.username}"
    
    def get_full_name(self):
        """
        Return the user's full name.
        """
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name or self.username
    
    def get_profile_display_name(self):
        """
        Return the name to display on profile.
        """
        return self.get_full_name()
    
    def is_journalist(self):
        return self.user_role == 'journalist'
    
    def is_author(self):
        return self.user_role == 'author'
    
    def is_editor(self):
        return self.user_role == 'editor'
    
    def is_admin_user(self):
        return self.user_role == 'admin' or self.is_staff
    
    def is_content_creator(self):
        """Check if user can create content (journalist or author)."""
        return self.user_role in ['journalist', 'author', 'editor']
    
    @property
    def full_name(self):
        """Property for easy access to full name."""
        return self.get_full_name()
