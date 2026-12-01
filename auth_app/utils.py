from django.contrib.auth import get_user_model
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode

from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .tokens import account_activation_token


def get_user_from_uid(uidb64):
    try:
        user_id = force_str(urlsafe_base64_decode(uidb64))
        return get_user_model().objects.filter(pk=user_id).first()
    except (ValueError, TypeError, OverflowError):
        return None


def activate_user(user):
    user.is_active = True
    user.save(update_fields=["is_active"])


def update_user_password(user, password):
    user.set_password(password)
    user.save(update_fields=["password"])


def find_active_user(email):
    return get_user_model().objects.filter(
        email__iexact=email,
        is_active=True,
    ).first()


def blacklist_refresh_token(token):
    try:
        RefreshToken(token).blacklist()
    except TokenError:
        pass


def get_refresh_user(refresh):
    return get_user_model().objects.filter(
        pk=refresh["user_id"],
        is_active=True,
    ).first()


def rotate_refresh_token(token):
    old_refresh = RefreshToken(token)
    user = get_refresh_user(old_refresh)
    if user is None:
        raise TokenError("Invalid user.")
    old_refresh.blacklist()
    return RefreshToken.for_user(user)


def build_registration_data(user):
    return {
        "user": {
            "id": user.id,
            "email": user.email,
        },
        "token": account_activation_token.make_token(user),
    }


def build_login_data(user):
    return {
        "detail": "Login successful",
        "user": {
            "id": user.id,
            "username": user.username,
        },
    }
