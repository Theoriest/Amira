"""
Custom permissions for Amira API.
"""

from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Permission to allow only authors/owners to edit their own objects.
    Handles both Article (author field) and Comment (user field).
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the author of the object
        # Handle both Article (author) and Comment (user) models
        obj_user = getattr(obj, 'author', None) or getattr(obj, 'user', None)
        return obj_user == request.user or request.user.is_staff


class IsEditor(permissions.BasePermission):
    """
    Permission to allow only editors and admins to access.
    """
    
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (request.user.is_editor() or request.user.is_staff)
        )


class IsJournalist(permissions.BasePermission):
    """
    Permission to allow only journalists to access.
    """
    
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (request.user.is_journalist() or request.user.is_staff)
        )


class IsContentCreator(permissions.BasePermission):
    """
    Permission to allow only content creators (journalists, authors, editors).
    """
    
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_content_creator()
        )
