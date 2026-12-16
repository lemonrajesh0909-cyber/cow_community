from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path("login/", auth_views.LoginView.as_view(template_name="layout/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("csrf-refresh/", views.csrf_refresh, name="csrf_refresh"),
    path("donate/", views.donate, name="donate"),
    path("donations/<int:donation_id>/verify/", views.verify_donation, name="verify_donation"),
    path("donations/<int:donation_id>/photo/", views.donation_photo, name="donation_photo"),
    path("donation-photos/<int:photo_id>/", views.donation_gallery_photo, name="donation_gallery_photo"),
    path("donations/<int:donation_id>/delete/", views.delete_donation, name="delete_donation"),
    path('create-admin/', views.create_admin, name="create_admin"),
]
