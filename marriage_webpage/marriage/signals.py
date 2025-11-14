from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

from .models import BlogPost, Image, Notification

User = get_user_model()


def notify_all_users(title, message, target_url=None):
    users = User.objects.filter(is_active=True)
    notifs = [Notification(user=u, title=title, message=message, target_url=target_url) for u in users]
    Notification.objects.bulk_create(notifs)


@receiver(post_save, sender=BlogPost)
def blogpost_post_save(sender, instance: BlogPost, created, **kwargs):
    # Notify users when a post becomes published.
    # Only notify on creation or when admin action explicitly marked the instance for notification
    should_notify = created or getattr(instance, '_notify_on_save', False)
    if instance.published and should_notify:
        title = f'New blog: {instance.title}'
        message = (instance.content[:180] + '...') if instance.content else instance.title
        target = f'/blog/{instance.id}/'
        notify_all_users(title, message, target_url=target)
        # cleanup flag if present
        if hasattr(instance, '_notify_on_save'):
            try:
                delattr(instance, '_notify_on_save')
            except Exception:
                pass


@receiver(post_save, sender=Image)
def image_post_save(sender, instance: Image, created, **kwargs):
    # Notify users when a new image is uploaded
    if created:
        title = f'New image: {instance.title}'
        message = f'{instance.title} uploaded by {instance.author}' if instance.author else instance.title
        target = '/gallery/'
        notify_all_users(title, message, target_url=target)
