
import os
import random
import string
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.http import HttpResponse, HttpResponseForbidden

from .forms import RegistrationForm, OTPForm, ProfileForm, BlogPostForm, VideoForm, ImageForm, NoticeForm, BlogSectionForm, MessageForm
from .models import User, Invitation, Video, BlogPost, Message, Image, Notice, BlogSection, Notification, CallRequest
from .utils import send_email_with_attachments, send_sms

# AJAX delete for chat messages
@login_required
def delete_message(request, msg_id):
    msg = get_object_or_404(Message, id=msg_id)
    if msg.sender != request.user:
        return HttpResponseForbidden('Not allowed')
    msg.delete()
    return HttpResponse('Deleted')


def generate_otp(length=6):
    return ''.join(random.choices(string.digits, k=length))


def index(request):
    return render(request, 'main/index.html')


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            otp = generate_otp()
            user.otp = otp
            user.otp_expiry = timezone.now() + timedelta(minutes=15)
            user.save()
            # send OTP email
            subject = 'Verify your email'
            body = f'Your verification OTP is {otp}. It is valid for 15 minutes.'
            try:
                send_email_with_attachments(subject, body, [user.email], None)
                messages.info(request, 'Verification OTP sent to email.')
            except Exception as e:
                messages.warning(request, 'Failed to send OTP email. Check server logs.')
            request.session['pending_user_id'] = user.id
            return redirect('main:verify_otp')
    else:
        form = RegistrationForm()
    return render(request, 'main/register.html', {'form': form})


def verify_otp(request):
    user_id = request.session.get('pending_user_id')
    if not user_id:
        messages.warning(request, 'No pending verification found.')
        return redirect('main:register')
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        form = OTPForm(request.POST)
        if form.is_valid():
            otp = form.cleaned_data['otp']
            if user.otp == otp and user.otp_expiry and user.otp_expiry > timezone.now():
                user.is_active = True
                user.email_verified = True
                user.otp = None
                user.otp_expiry = None
                user.save()
                login(request, user)
                messages.success(request, 'Email verified and logged in.')
                return redirect('main:complete_profile')
            messages.error(request, 'Invalid or expired OTP.')
    else:
        form = OTPForm()
    return render(request, 'main/verify_otp.html', {'form': form})


@login_required
def complete_profile(request):
    if not request.user.first_login:
        messages.info(request, 'Profile already completed.')
        return redirect('main:index')
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            user = form.save(commit=False)
            user.first_login = False
            user.save()
            # send invitation attachments from media/invitations or a folder in project
            attachments = []
            invitations_dir = os.path.join(settings.MEDIA_ROOT, 'invitations')
            if os.path.isdir(invitations_dir):
                for f in os.listdir(invitations_dir):
                    attachments.append(os.path.join(invitations_dir, f))
            subject = 'Your Invitation'
            body = f'Hello {user.get_full_name() or user.username}, please find your invitation attached.'
            try:
                send_email_with_attachments(subject, body, [user.email], attachments)
                Invitation.objects.create(user=user, via_email=True, via_sms=bool(user.mobile))
                messages.success(request, 'Invitation sent to your email.')
            except Exception as e:
                messages.warning(request, 'Failed to send invitation email; check logs.')
            if user.mobile:
                sms_body = f'Hello {user.get_full_name() or user.username}, invitation sent to your email.'
                try:
                    send_sms(user.mobile, sms_body)
                    messages.info(request, 'SMS sent (or logged).')
                except Exception:
                    messages.warning(request, 'Failed to send SMS; check logs.')
            return redirect('main:index')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'main/complete_profile.html', {'form': form})


def gallery(request):
    videos = Video.objects.all().order_by('-uploaded_at')
    return render(request, 'main/gallery.html', {'videos': videos})


@login_required
def create_blog(request):
    if request.method == 'POST':
        form = BlogPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Blog post created')
            return redirect('main:blog_list')
    else:
        form = BlogPostForm()
    return render(request, 'main/blog_form.html', {'form': form})


@login_required
def edit_blog(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)
    if request.user != post.author and not request.user.is_staff:
        messages.error(request, 'Permission denied')
        return redirect('main:blog_list')
    if request.method == 'POST':
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Post updated')
            return redirect('main:blog_list')
    else:
        form = BlogPostForm(instance=post)
    return render(request, 'main/blog_form.html', {'form': form, 'post': post})


@login_required
def delete_blog(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)
    if request.user != post.author and not request.user.is_staff:
        messages.error(request, 'Permission denied')
    else:
        post.delete()
        messages.success(request, 'Post deleted')
    return redirect('main:blog_list')


@login_required
def create_video(request):
    if request.method == 'POST':
        form = VideoForm(request.POST, request.FILES)
        if form.is_valid():
            vid = form.save(commit=False)
            vid.author = request.user
            vid.save()
            messages.success(request, 'Video uploaded')
            return redirect('main:gallery')
    else:
        form = VideoForm()
    return render(request, 'main/video_form.html', {'form': form})


@login_required
def delete_video(request, video_id):
    vid = get_object_or_404(Video, id=video_id)
    if request.user != vid.author and not request.user.is_staff:
        messages.error(request, 'Permission denied')
    else:
        vid.delete()
        messages.success(request, 'Video deleted')
    return redirect('main:gallery')


@login_required
def create_image(request):
    if request.method == 'POST':
        form = ImageForm(request.POST, request.FILES)
        if form.is_valid():
            img = form.save(commit=False)
            img.author = request.user
            img.save()
            messages.success(request, 'Image uploaded')
            return redirect('main:gallery')
    else:
        form = ImageForm()
    return render(request, 'main/image_form.html', {'form': form})


@login_required
def delete_image(request, image_id):
    img = get_object_or_404(Image, id=image_id)
    if request.user != img.author and not request.user.is_staff:
        messages.error(request, 'Permission denied')
    else:
        img.delete()
        messages.success(request, 'Image deleted')
    return redirect('main:gallery')
 

def staff_required(view_func):
    """Decorator that restricts a view to staff users.

    Defined early so it can be used as a decorator elsewhere in this module.
    """
    return user_passes_test(lambda u: u.is_staff)(view_func)


@staff_required
def notice_list(request):
    notices = Notice.objects.all().order_by('-created_at')
    return render(request, 'main/notice_list.html', {'notices': notices})


@staff_required
def notice_create(request):
    if request.method == 'POST':
        form = NoticeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Notice created')
            return redirect('main:notice_list')
    else:
        form = NoticeForm()
    return render(request, 'main/notice_form.html', {'form': form})


@staff_required
def notice_edit(request, notice_id):
    note = get_object_or_404(Notice, id=notice_id)
    if request.method == 'POST':
        form = NoticeForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            messages.success(request, 'Notice updated')
            return redirect('main:notice_list')
    else:
        form = NoticeForm(instance=note)
    return render(request, 'main/notice_form.html', {'form': form, 'note': note})


@staff_required
def notice_delete(request, notice_id):
    note = get_object_or_404(Notice, id=notice_id)
    note.delete()
    messages.success(request, 'Notice deleted')
    return redirect('main:notice_list')


def blog_list(request):
    posts = BlogPost.objects.filter(published=True).order_by('-created_at')
    return render(request, 'main/blog_list.html', {'posts': posts})


def blog_detail(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)
    sections = post.sections.all()
    return render(request, 'main/blog_detail.html', {'post': post, 'sections': sections})


def blog_detail_partial(request, post_id):
    """Return a partial HTML snippet of the blog detail for AJAX/modal display."""
    post = get_object_or_404(BlogPost, id=post_id)
    sections = post.sections.all()
    return render(request, 'main/_blog_detail_partial.html', {'post': post, 'sections': sections})


@login_required
def section_add(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)
    if request.user != post.author and not request.user.is_staff:
        messages.error(request, 'Permission denied')
        return redirect('main:blog_detail', post_id=post.id)
    if request.method == 'POST':
        form = BlogSectionForm(request.POST, request.FILES)
        if form.is_valid():
            sec = form.save(commit=False)
            sec.post = post
            sec.save()
            messages.success(request, 'Section added')
            return redirect('main:blog_detail', post_id=post.id)
    else:
        form = BlogSectionForm()
    return render(request, 'main/blog_section_form.html', {'form': form, 'post': post})


@login_required
def section_edit(request, section_id):
    sec = get_object_or_404(BlogSection, id=section_id)
    if request.user != sec.post.author and not request.user.is_staff:
        messages.error(request, 'Permission denied')
        return redirect('main:blog_detail', post_id=sec.post.id)
    if request.method == 'POST':
        form = BlogSectionForm(request.POST, request.FILES, instance=sec)
        if form.is_valid():
            form.save()
            messages.success(request, 'Section updated')
            return redirect('main:blog_detail', post_id=sec.post.id)
    else:
        form = BlogSectionForm(instance=sec)
    return render(request, 'main/blog_section_form.html', {'form': form, 'post': sec.post, 'section': sec})


@login_required
def section_delete(request, section_id):
    sec = get_object_or_404(BlogSection, id=section_id)
    post_id = sec.post.id
    if request.user != sec.post.author and not request.user.is_staff:
        messages.error(request, 'Permission denied')
    else:
        sec.delete()
        messages.success(request, 'Section deleted')
    return redirect('main:blog_detail', post_id=post_id)


@login_required
def chat_with(request, other_id):
    other = get_object_or_404(User, id=other_id)
    # ensure only registered members can chat
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Message.objects.create(sender=request.user, recipient=other, content=content)
            messages.success(request, 'Message sent')
            return redirect('main:chat_with', other_id=other.id)
    messages_qs = Message.objects.filter(
        (Q(sender=request.user) & Q(recipient=other)) | (Q(sender=other) & Q(recipient=request.user))
    ).order_by('timestamp')
    return render(request, 'main/chat.html', {'other': other, 'messages': messages_qs, 'user': request.user})


@login_required
def send_message(request, other_id):
    """Handle message send with optional attachment via POST (form-data)."""
    other = get_object_or_404(User, id=other_id)
    if request.method == 'POST':
        form = MessageForm(request.POST, request.FILES)
        # Set recipient before validation if not present in POST
        if not form.data.get('recipient'):
            form.data = form.data.copy()
            form.data['recipient'] = str(other.id)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.sender = request.user
            msg.recipient = other
            msg.save()
            # Only create notification for special message types (not for every chat message)
            if msg.message_type in ['call', 'video_call', 'special']:
                Notification.objects.create(
                    user=other,
                    title='Incoming call' if msg.message_type.startswith('call') else 'Special message',
                    message=(msg.content or ''),
                    target_url=f'/chat/{request.user.id}/'
                )
            # For text, image, video, file: just show in chat, no notification
            return render(request, 'main/_message_item.html', {'msg': msg})
        else:
            return render(request, 'main/_error.html', {'errors': form.errors})
    return redirect('main:chat_with', other_id=other.id)


@login_required
def fetch_messages(request, other_id):
    other = get_object_or_404(User, id=other_id)
    # return messages between users ordered by timestamp
    msgs = Message.objects.filter(
        (Q(sender=request.user) & Q(recipient=other)) | (Q(sender=other) & Q(recipient=request.user))
    ).order_by('timestamp')
    return render(request, 'main/_messages_list.html', {'messages': msgs, 'user': request.user})


@login_required
def fetch_notifications(request):
    notifs = request.user.notifications.filter(read=False)
    # mark them read? We'll return and leave marking to a separate endpoint
    return render(request, 'main/_notifications_list.html', {'notifications': notifs})


@login_required
def call_request(request, other_id):
    other = get_object_or_404(User, id=other_id)
    # create a CallRequest and notify callee
    call = CallRequest.objects.create(caller=request.user, callee=other)
    Notification.objects.create(user=other, title='Incoming call', message=f'Call from {request.user.get_full_name() or request.user.username}', target_url=f'/chat/{request.user.id}/')
    return redirect('main:chat_with', other_id=other.id)


@staff_required
def notify_post(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)
    title = f'New blog: {post.title}'
    message = (post.content[:180] + '...') if post.content else post.title
    target = f'/blog/{post.id}/'
    users = User.objects.filter(is_active=True)
    notifs = [Notification(user=u, title=title, message=message, target_url=target) for u in users]
    Notification.objects.bulk_create(notifs)
    messages.success(request, f'Notifications created for {users.count()} users.')
    return redirect('main:blog_detail', post_id=post.id)


@staff_required
def notify_image(request, image_id):
    img = get_object_or_404(Image, id=image_id)
    title = f'New image: {img.title}'
    message = img.title or ''
    target = '/gallery/'
    users = User.objects.filter(is_active=True)
    notifs = [Notification(user=u, title=title, message=message, target_url=target) for u in users]
    Notification.objects.bulk_create(notifs)
    messages.success(request, f'Notifications created for {users.count()} users.')
    return redirect('main:gallery')


@staff_required
def notify_video(request, video_id):
    vid = get_object_or_404(Video, id=video_id)
    title = f'New video: {vid.title}'
    message = vid.title or ''
    target = '/gallery/'
    users = User.objects.filter(is_active=True)
    notifs = [Notification(user=u, title=title, message=message, target_url=target) for u in users]
    Notification.objects.bulk_create(notifs)
    messages.success(request, f'Notifications created for {users.count()} users.')
    return redirect('main:gallery')


def staff_required(view_func):
    return user_passes_test(lambda u: u.is_staff)(view_func)


@staff_required
def admin_dashboard(request):
    total_users = User.objects.count()
    total_invitations = Invitation.objects.count()
    return render(request, 'main/admin_dashboard.html', {'total_users': total_users, 'total_invitations': total_invitations})


@staff_required
def user_list(request):
    q = request.GET.get('q', '')
    users = User.objects.all().order_by('-date_joined')
    if q:
        users = users.filter(Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(email__icontains=q) | Q(mobile__icontains=q) | Q(address__icontains=q) | Q(username__icontains=q))
    paginator = Paginator(users, 20)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)
    return render(request, 'main/user_list.html', {'page_obj': page_obj, 'q': q})
