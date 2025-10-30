"""
Admin configuration for User model.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from .models import CustomUser


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = '__all__'


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name')


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    
    # Define complete fieldsets without relying on BaseUserAdmin
    fieldsets = (
        ('Account Information', {
            'fields': ('id', 'username', 'email', 'password', 'first_name', 'last_name')
        }),
        ('Permissions & Status', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Profile Information', {
            'fields': ('bio', 'avatar', 'user_role', 'location', 'phone_number', 'date_of_birth')
        }),
        ('Verification & Status', {
            'fields': ('is_verified', 'is_suspended', 'profile_visibility')
        }),
        ('Social Links', {
            'fields': ('website', 'twitter', 'linkedin')
        }),
        ('Preferences', {
            'fields': ('receive_notifications', 'receive_newsletter')
        }),
        ('Timestamps', {
            'fields': ('date_joined', 'date_updated', 'last_login'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2')
        }),
        ('Additional Information', {
            'fields': ('user_role', 'bio', 'first_name', 'last_name'),
        }),
    )
    
    list_display = ('username', 'email', 'get_full_name', 'user_role', 'is_verified', 'is_active', 'date_joined')
    list_filter = ('user_role', 'is_verified', 'is_suspended', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    readonly_fields = ('id', 'date_joined', 'date_updated', 'last_login')
