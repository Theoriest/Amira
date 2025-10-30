"""
Signals for user app.
Handles user creation and deletion operations.
"""

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import CustomUser
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender=CustomUser)
def user_post_save(sender, instance, created, **kwargs):
    """
    Signal handler for when a user is created or updated.
    """
    if created:
        logger.info(f"New user created: {instance.username} ({instance.email})")
    else:
        logger.debug(f"User updated: {instance.username}")


@receiver(post_delete, sender=CustomUser)
def user_post_delete(sender, instance, **kwargs):
    """
    Signal handler for when a user is deleted.
    """
    logger.warning(f"User deleted: {instance.username} ({instance.email})")
    
    # Delete user avatar if it exists
    if instance.avatar:
        instance.avatar.delete(save=False)
