from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("home/", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("login_admin/", views.login_admin, name="login_admin"),
    path("login_student/", views.login_student, name="login_student"),
    path("logout/", views.logout, name="logout"),
    path("dashboard_admin/", views.dashboard_admin, name="dashboard_admin"),
    path("dashboard_student/", views.dashboard_student, name="dashboard_student"),
    path("raise_complaint/", views.raise_complaint, name="raise_complaint"),
    path("my_complaints/", views.my_complaints, name="my_complaints"),
    path("complaint_edit/<int:pk>/", views.complaint_edit, name="complaint_edit"),
    path("complaint_delete/<int:pk>/", views.complaint_delete, name="complaint_delete"),
    path("complaint/<int:pk>/", views.complaint_detail, name="complaint_detail"),
    path("complaint/<int:pk>/status/", views.update_status, name="update_status"),
    path("profile/", views.profile, name="profile"),
    path(
        "password_change/",
        auth_views.PasswordChangeView.as_view(template_name="password_change.html"),
        name="password_change",
    ),
    path(
        "password_change/done/",
        auth_views.PasswordChangeDoneView.as_view(
            template_name="password_change_done.html"
        ),
        name="password_change_done",
    ),
    path("notifications/", views.notifications_list, name="notifications_list"),
    path(
        "notifications/<int:pk>/read/",
        views.mark_notification_read,
        name="mark_notification_read",
    ),
    path(
        "contact_message/<int:pk>/delete/",
        views.contact_message_delete,
        name="contact_message_delete",
    ),
]
