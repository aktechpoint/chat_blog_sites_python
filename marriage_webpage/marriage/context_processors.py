from typing import Dict


def notifications(request) -> Dict:
    """Provide unread notification count and recent notifications for templates.

    Returns:
        dict: {
            'unread_notifications_count': int,
            'recent_notifications': QuerySet | list
        }
    """
    user = getattr(request, 'user', None)
    if user and user.is_authenticated:
        # Related manager `notifications` is expected on the user model.
        try:
            unread = user.notifications.filter(read=False).count()
            recent = user.notifications.all()[:5]
        except Exception:
            # If the relation doesn't exist or something else fails, fall back
            unread = 0
            recent = []
    else:
        unread = 0
        recent = []

    return {
        'unread_notifications_count': unread,
        'recent_notifications': recent,
    }
