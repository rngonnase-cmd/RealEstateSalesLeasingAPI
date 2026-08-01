from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    EmailVerificationView,
    LoginView,
    LogoutView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    ProfileView,
    RegisterView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("reset-password/", PasswordResetRequestView.as_view(), name="auth-reset-password"),
    path("reset-password/confirm/", PasswordResetConfirmView.as_view(), name="auth-reset-password-confirm"),
    path("verify-email/", EmailVerificationView.as_view(), name="auth-verify-email"),
    path("profile/", ProfileView.as_view(), name="auth-profile"),
]
