"""
URL configuration for user app.
"""

from django.urls import path
from . import views

app_name = 'user'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/<str:username>/', views.profile_detail, name='profile_detail'),
    path('role-selection/', views.role_selection, name='role_selection'),
    path('change-password/', views.change_password, name='change_password'),
]
