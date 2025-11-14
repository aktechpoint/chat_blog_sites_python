from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, Invitation, Notice, Video, Image, 
    BlogPost, BlogSection, Message, Notification, CallRequest
)
from django.contrib import messages
from django.contrib.auth import get_user_model

UserModel = get_user_model()


# -------------------------------
# ✅ Custom User Admin
# -------------------------------
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'username', 'email', 'first_name', 'last_name',
        'mobile', 'date_of_birth', 'is_staff', 'email_verified'
    )
    list_filter = ('is_staff', 'is_superuser', 'email_verified', 'first_login')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'mobile')
    ordering = ('username',)

    # Extend default fieldsets to include custom fields
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': (
                'mobile', 'address', 'date_of_birth', 'profile_image',
                'first_login', 'email_verified', 'otp', 'otp_expiry', 'last_seen'
            )
        }),
    )

    # For use when adding a new user via admin
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': (
                'mobile', 'address', 'date_of_birth', 'profile_image',
                'email_verified'
            )
        }),
    )


# -------------------------------
# ✅ Invitation Admin
# -------------------------------
@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ('user', 'sent_at', 'via_email', 'via_sms')
    list_filter = ('via_email', 'via_sms', 'sent_at')
    search_fields = ('user__username', 'user__email')


# -------------------------------
# ✅ Notice Admin
# -------------------------------
@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'content')


# -------------------------------
# ✅ Video Admin
# -------------------------------
@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('title', 'author__username')


# -------------------------------
# ✅ Image Admin
# -------------------------------
@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('title', 'author__username')
    actions = ['notify_users']

    def notify_users(self, request, queryset):
        users = UserModel.objects.filter(is_active=True)
        created = 0
        for img in queryset:
            notifs = [Notification(user=u, title=f'New image: {img.title}', message=(img.title or ''), target_url='/gallery/') for u in users]
            Notification.objects.bulk_create(notifs)
            created += users.count()
        self.message_user(request, f'Notifications created for {created} users.', level=messages.SUCCESS)
    notify_users.short_description = 'Notify all users about selected images'


# -------------------------------
# ✅ Blog Admin (with Inline Sections)
# -------------------------------
class BlogSectionInline(admin.StackedInline):
    model = BlogSection
    extra = 1


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'published', 'created_at')
    list_filter = ('published', 'created_at')
    search_fields = ('title', 'author__username', 'content')
    inlines = [BlogSectionInline]
    actions = ['make_published']

    def make_published(self, request, queryset):
        # Mark selected posts as published and save each so post_save signals run (notifications created there)
        count = 0
        for post in queryset:
            if not post.published:
                post.published = True
                # mark so that post_save signal will notify
                setattr(post, '_notify_on_save', True)
                post.save()
                count += 1
        self.message_user(request, f'{count} post(s) marked as published. Notifications created.', level=messages.SUCCESS)
    make_published.short_description = 'Mark selected posts as published and notify users'


# -------------------------------
# ✅ Message Admin
# -------------------------------
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'recipient', 'message_type', 'timestamp', 'is_read')
    list_filter = ('is_read', 'message_type', 'timestamp')
    search_fields = ('sender__username', 'recipient__username', 'content')


# -------------------------------
# ✅ Notification Admin
# -------------------------------
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'created_at', 'read')
    list_filter = ('read', 'created_at')
    search_fields = ('title', 'message', 'user__username')


# -------------------------------
# ✅ Call Request Admin
# -------------------------------
@admin.register(CallRequest)
class CallRequestAdmin(admin.ModelAdmin):
    list_display = ('caller', 'callee', 'created_at', 'accepted', 'declined')
    list_filter = ('accepted', 'declined', 'created_at')
    search_fields = ('caller__username', 'callee__username')
