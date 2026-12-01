from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.html import strip_tags
from django.utils.http import urlsafe_base64_encode

from .tokens import account_activation_token


def build_frontend_url(user, token, page):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    params = urlencode({"uid": uid, "token": token})
    return f"{settings.FRONTEND_URL}/pages/auth/{page}?{params}"


def build_logo_url(request):
    return request.build_absolute_uri("/static/emails/Logo.svg")


def build_plain_message(html_message, context):
    plain_message = strip_tags(html_message)
    plain_message = " ".join(plain_message.split())
    link = context.get("activation_url") or context.get("reset_url")
    return f"{plain_message}\n\n{link}"


def send_html_email(subject, template, context, recipient):
    html_message = render_to_string(template, context)
    plain_message = build_plain_message(html_message, context)
    send_mail(
        subject=subject,
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        html_message=html_message,
        fail_silently=False,
    )


def send_activation_email(user, request):
    token = account_activation_token.make_token(user)
    context = {
        "username": user.username,
        "activation_url": build_frontend_url(user, token, "activate.html"),
        "logo_url": build_logo_url(request),
    }
    send_html_email(
        "Confirm your email",
        "emails/activation.html",
        context,
        user.email,
    )


def send_password_reset_email(user, request):
    token = default_token_generator.make_token(user)
    context = {
        "reset_url": build_frontend_url(
            user, token, "confirm_password.html"
        ),
        "logo_url": build_logo_url(request),
    }
    send_html_email(
        "Reset your Password",
        "emails/password_reset.html",
        context,
        user.email,
    )
