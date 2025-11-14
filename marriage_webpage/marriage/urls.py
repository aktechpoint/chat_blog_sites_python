
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'main'

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('login/', auth_views.LoginView.as_view(template_name='main/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', views.complete_profile, name='complete_profile'),
    path('gallery/', views.gallery, name='gallery'),
    path('blog/', views.blog_list, name='blog_list'),
    path('blog/create/', views.create_blog, name='create_blog'),
    path('blog/<int:post_id>/edit/', views.edit_blog, name='edit_blog'),
    path('blog/<int:post_id>/delete/', views.delete_blog, name='delete_blog'),
    path('blog/<int:post_id>/', views.blog_detail, name='blog_detail'),
    path('blog/<int:post_id>/partial/', views.blog_detail_partial, name='blog_detail_partial'),
    path('blog/<int:post_id>/notify/', views.notify_post, name='notify_post'),
    path('blog/<int:post_id>/section/add/', views.section_add, name='section_add'),
    path('blog/section/<int:section_id>/edit/', views.section_edit, name='section_edit'),
    path('blog/section/<int:section_id>/delete/', views.section_delete, name='section_delete'),
    path('blog/create/', views.create_blog, name='create_blog'),
    path('blog/<int:post_id>/edit/', views.edit_blog, name='edit_blog'),
    path('blog/<int:post_id>/delete/', views.delete_blog, name='delete_blog'),
    path('chat/<int:other_id>/', views.chat_with, name='chat_with'),
    path('chat/<int:other_id>/send/', views.send_message, name='send_message'),
    path('chat/<int:other_id>/fetch/', views.fetch_messages, name='fetch_messages'),
    path('notifications/fetch/', views.fetch_notifications, name='fetch_notifications'),
    path('call/request/<int:other_id>/', views.call_request, name='call_request'),
    path('video/upload/', views.create_video, name='create_video'),
    path('video/<int:video_id>/delete/', views.delete_video, name='delete_video'),
    path('image/upload/', views.create_image, name='create_image'),
    path('image/<int:image_id>/delete/', views.delete_image, name='delete_image'),
    path('image/<int:image_id>/notify/', views.notify_image, name='notify_image'),
    path('video/<int:video_id>/notify/', views.notify_video, name='notify_video'),
    path('notices/', views.notice_list, name='notice_list'),
    path('notices/create/', views.notice_create, name='notice_create'),
    path('notices/<int:notice_id>/edit/', views.notice_edit, name='notice_edit'),
    path('notices/<int:notice_id>/delete/', views.notice_delete, name='notice_delete'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('users/', views.user_list, name='user_list'),
    path('chat/message/<int:msg_id>/delete/', views.delete_message, name='delete_message'),
    # password reset flows using Django built-ins
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='main/password_reset_form.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='main/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='main/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='main/password_reset_complete.html'), name='password_reset_complete'),
]
