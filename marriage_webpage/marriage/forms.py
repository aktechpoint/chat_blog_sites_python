from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import (
    User,
    BlogPost,
    Video,
    Image,
    Notice,
    BlogSection,
    Message,
    Notification
)

# -------------------- USER REGISTRATION --------------------
class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


# -------------------- OTP FORM --------------------
class OTPForm(forms.Form):
    otp = forms.CharField(max_length=10, label='Enter OTP')


# -------------------- USER PROFILE --------------------
class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'mobile', 'address', 'profile_image']


# -------------------- BLOG POST --------------------
class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ['title', 'content', 'published']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 5}),
        }


# -------------------- BLOG SECTION --------------------
class BlogSectionForm(forms.ModelForm):
    class Meta:
        model = BlogSection
        fields = ['order', 'section_type', 'title', 'subtitle', 'content', 'image', 'video']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
        }


# -------------------- VIDEO --------------------
class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['title', 'file']


# -------------------- IMAGE --------------------
class ImageForm(forms.ModelForm):
    class Meta:
        model = Image
        fields = ['title', 'image']


# -------------------- NOTICE --------------------
class NoticeForm(forms.ModelForm):
    class Meta:
        model = Notice
        fields = ['title', 'content', 'is_active']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
        }


# -------------------- MESSAGE --------------------
class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        # The Message model defines the recipient field (not 'receiver')
        fields = ['recipient', 'content', 'attachment', 'message_type']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3}),
        }


# -------------------- NOTIFICATION --------------------
class NotificationForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = ['user', 'title', 'message', 'target_url', 'read']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3}),
        }
