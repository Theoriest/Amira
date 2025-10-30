"""
Views for user authentication and profile management.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.urls import reverse_lazy
from django.views.generic import DetailView, UpdateView
from .models import CustomUser
from .forms import (
    CustomUserCreationForm, UserProfileForm,
    UserRoleSelectionForm, PasswordChangeForm
)


@require_http_methods(["GET", "POST"])
def register(request):
    """
    User registration view.
    """
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.user_role = 'reader'  # Default role
            user.save()
            messages.success(request, 'Registration successful! Please log in.')
            return redirect('user:login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'user/register.html', {'form': form})


@require_http_methods(["GET", "POST"])
def login_view(request):
    """
    User login view.
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(request, f'Welcome back, {user.get_full_name()}!')
                next_url = request.GET.get('next', 'articles:article_list')
                return redirect(next_url)
            else:
                messages.error(request, 'Your account is inactive.')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'user/login.html')


@login_required
@require_http_methods(["GET"])
def logout_view(request):
    """
    User logout view.
    """
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('articles:article_list')


@login_required
@require_http_methods(["GET", "POST"])
def profile(request):
    """
    User profile view - display and edit profile.
    """
    user = request.user
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('user:profile')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = UserProfileForm(instance=user)
    
    return render(request, 'user/profile.html', {
        'form': form,
        'user': user
    })


@login_required
@require_http_methods(["GET", "POST"])
def role_selection(request):
    """
    Allow users to select their role during onboarding.
    """
    if request.method == 'POST':
        form = UserRoleSelectionForm(request.POST)
        if form.is_valid():
            request.user.user_role = form.cleaned_data['user_role']
            if form.cleaned_data.get('bio'):
                request.user.bio = form.cleaned_data['bio']
            request.user.save()
            messages.success(request, f'You are now registered as a {request.user.get_user_role_display()}.')
            return redirect('articles:article_list')
    else:
        form = UserRoleSelectionForm()
    
    return render(request, 'user/role_selection.html', {'form': form})


@login_required
@require_http_methods(["GET"])
def profile_detail(request, username):
    """
    Display a user's public profile.
    """
    user = get_object_or_404(CustomUser, username=username, profile_visibility='public')
    
    context = {
        'profile_user': user,
        'is_own_profile': request.user == user,
    }
    
    return render(request, 'user/profile_detail.html', context)


@login_required
@require_http_methods(["GET", "POST"])
def change_password(request):
    """
    Allow users to change their password.
    """
    if request.method == 'POST':
        form = PasswordChangeForm(request.POST)
        if form.is_valid():
            user = request.user
            if user.check_password(form.cleaned_data['old_password']):
                user.set_password(form.cleaned_data['new_password1'])
                user.save()
                # Re-authenticate the user to keep them logged in
                login(request, user)
                messages.success(request, 'Your password has been changed successfully.')
                return redirect('user:profile')
            else:
                messages.error(request, 'Your old password is incorrect.')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{error}')
    else:
        form = PasswordChangeForm()
    
    return render(request, 'user/change_password.html', {'form': form})
