
from django.urls import path

from .views import (
    ActivationView,
    CSRFTokenView,
    CurrentUserView,
    LoginView,
    LogoutView,
    RegistrationView,
)


urlpatterns = [
    path(
        "register/",
        RegistrationView.as_view(),
        name="register",
    ),
    path(
        "activate/<uidb64>/<token>/",
        ActivationView.as_view(),
        name="activate",
    ),
    path(
        "login/",
        LoginView.as_view(),
        name="login",
    ),
    path(
        "logout/",
        LogoutView.as_view(),
        name="logout",
    ),
    path(
        "csrf/",
        CSRFTokenView.as_view(),
        name="csrf",
    ),
    path(
        "me/",
        CurrentUserView.as_view(),
        name="current-user",
    ),
]
