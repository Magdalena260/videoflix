from django.conf import settings


def set_access_cookie(response, access_token):
    """Set the HTTP-only access token cookie."""
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        max_age=15 * 60,
        path="/",
    )


def set_refresh_cookie(response, refresh_token):
    """Set the HTTP-only refresh token cookie."""
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        max_age=24 * 60 * 60,
        path="/api/",
    )


def set_auth_cookies(response, access_token, refresh_token):
    """Set both authentication cookies."""
    set_access_cookie(response, access_token)
    set_refresh_cookie(response, refresh_token)
    return response


def delete_auth_cookies(response):
    """Delete both authentication cookies."""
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
