from notifications.models import Notification
from django.utils import timezone

def notify_user(user, title, message):
    Notification.objects.create(
        user=user,
        title=title,
        message=message,
        timestamp=timezone.now(),
        is_read=False
    )
