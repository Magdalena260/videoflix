#
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from .tokens import account_activation_token


def send_activation_email(user, request):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = account_activation_token.make_token(user)
    path = reverse(
        "activate",
        kwargs={"uidb64": uid, "token": token},
    )
    domain = get_current_site(request).domain
    activation_url = f"{request.scheme}://{domain}{path}"

    send_mail(
        "Activate your Videoflix account",
        f"Activate your account here:\n{activation_url}",
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )


def send_password_reset_email(user, request):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    path = reverse(
        "password_confirm",
        kwargs={"uidb64": uid, "token": token},
    )
    domain = get_current_site(request).domain
    reset_url = f"{request.scheme}://{domain}{path}"

    send_mail(
        "Reset your Videoflix password",
        f"Reset your password here:\n{reset_url}",
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )
