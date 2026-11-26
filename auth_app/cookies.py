
from django.conf import settings


def set_auth_cookies(response, access_token, refresh_token):
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        max_age=15 * 60,
    )

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        max_age=24 * 60 * 60,
        path="/api/",
    )

    return response


def delete_auth_cookies(response):
    response.delete_cookie(
        "access_token",
        path="/",
        samesite="Lax",
    )
    response.delete_cookie(
        "refresh_token",
        path="/api/",
        samesite="Lax",
    )
    return response
