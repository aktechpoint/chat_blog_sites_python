import os
import logging

from django.conf import settings
from django.core.mail import EmailMessage

logger = logging.getLogger(__name__)


def send_email_with_attachments(subject, body, recipients, attachments=None, from_email=None):
    """Send an email with optional file attachments.

    - subject: str
    - body: str
    - recipients: list[str]
    - attachments: None or iterable of file paths
    - from_email: optional override (falls back to settings.DEFAULT_FROM_EMAIL)
    """
    # Prefer explicit from_email, then DEFAULT_FROM_EMAIL, then EMAIL_HOST_USER
    from_email = from_email or getattr(settings, 'DEFAULT_FROM_EMAIL', None) or getattr(settings, 'EMAIL_HOST_USER', None)
    msg = EmailMessage(subject=subject, body=body, from_email=from_email, to=recipients)

    if attachments:
        for path in attachments:
            try:
                if not path:
                    continue
                if os.path.exists(path) and os.path.isfile(path):
                    with open(path, 'rb') as f:
                        content = f.read()
                    msg.attach(os.path.basename(path), content)
                else:
                    logger.warning('Attachment path not found or not a file: %s', path)
            except Exception:
                logger.exception('Failed to attach file: %s', path)

    # Log prior to sending to help debugging SMTP issues
    logger.info('Sending email subject=%s to=%s from=%s (attachments=%s)', subject, recipients, from_email, bool(attachments))
    # Let exceptions bubble so callers can handle/log them; fail_silently=False by default
    return msg.send(fail_silently=False)


def send_sms(mobile, body):
    """Send an SMS. This is a placeholder that logs the message.

    Replace with integration to an SMS provider if desired. Returning True to signal success.
    """
    try:
        logger.info('send_sms to %s: %s', mobile, body)
        # If you integrate with a provider, do it here and raise on failure.
        return True
    except Exception:
        logger.exception('Failed to send SMS to %s', mobile)
        return False
