"""
Celery configuration for Amira project.
"""

import os
from celery import Celery

# Set default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Amira.settings.development')

# Create Celery app
app = Celery('Amira')

# Load configuration from Django settings with CELERY namespace
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from all registered Django apps
app.autodiscover_tasks()

# Optional: Debug task
@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
