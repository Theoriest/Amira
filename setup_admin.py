#!/usr/bin/env python
"""Setup admin user for testing."""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Amira.settings.development')
django.setup()

from user.models import CustomUser

# Delete old admin if exists
CustomUser.objects.filter(username='admin').delete()

# Create new admin
admin = CustomUser.objects.create_superuser(
    username='admin',
    email='admin@test.com',
    password='admin123'
)
print(f'✅ Created admin user: {admin.username}')
print(f'📧 Email: {admin.email}')
print(f'🔑 Password: admin123')
