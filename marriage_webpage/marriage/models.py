from django.conf import settings
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    mobile = models.CharField(max_length=30, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    first_login = models.BooleanField(default=True)
    email_verified = models.BooleanField(default=False)
    otp = models.CharField(max_length=10, blank=True, null=True)
    otp_expiry = models.DateTimeField(blank=True, null=True)
    last_seen = models.DateTimeField(blank=True, null=True)
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)

    def __str__(self):
        return self.get_full_name() or self.username or self.email


class Invitation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='invitations')
    attachment = models.FileField(upload_to='invitations/', blank=True, null=True)
    sent_at = models.DateTimeField(auto_now_add=True)
    via_email = models.BooleanField(default=True)
    via_sms = models.BooleanField(default=False)

    def __str__(self):
        return f'Invitation to {self.user} at {self.sent_at}'


class Notice(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Video(models.Model):
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='videos/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='videos')

    def __str__(self):
        return self.title


class Image(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='images/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='images')

    def __str__(self):
        return self.title


class BlogPost(models.Model):
    title = models.CharField(max_length=250)
    content = models.TextField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class BlogSection(models.Model):
    TEXT = 'text'
    IMAGE = 'image'
    VIDEO = 'video'
    SECTION_TYPES = [
        (TEXT, 'Text'),
        (IMAGE, 'Image'),
        (VIDEO, 'Video'),
    ]

    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='sections')
    order = models.PositiveIntegerField(default=0)
    section_type = models.CharField(max_length=10, choices=SECTION_TYPES, default=TEXT)
    title = models.CharField(max_length=250, blank=True, null=True)
    subtitle = models.CharField(max_length=250, blank=True, null=True)
    content = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='blog_images/', blank=True, null=True)
    video = models.FileField(upload_to='blog_videos/', blank=True, null=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.post.title} - section {self.order} ({self.section_type})'


class Message(models.Model):
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField(blank=True, null=True)
    attachment = models.FileField(upload_to='message_attachments/', blank=True, null=True)

    MESSAGE_TEXT = 'text'
    MESSAGE_IMAGE = 'image'
    MESSAGE_VIDEO = 'video'
    MESSAGE_FILE = 'file'
    MESSAGE_TYPES = [
        (MESSAGE_TEXT, 'Text'),
        (MESSAGE_IMAGE, 'Image'),
        (MESSAGE_VIDEO, 'Video'),
        (MESSAGE_FILE, 'File'),
    ]
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, default=MESSAGE_TEXT)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f'Message from {self.sender} to {self.recipient} at {self.timestamp}'


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)
    target_url = models.CharField(max_length=500, blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Notification for {self.user}: {self.title}'


class CallRequest(models.Model):
    caller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='outgoing_calls')
    callee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='incoming_calls')
    created_at = models.DateTimeField(auto_now_add=True)
    accepted = models.BooleanField(default=False)
    declined = models.BooleanField(default=False)

    def __str__(self):
        return f'Call from {self.caller} to {self.callee} at {self.created_at}'
