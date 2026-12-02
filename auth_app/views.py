
from django.contrib.auth.tokens import default_token_generator
from django.middleware.csrf import get_token

from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .authentication import CookieJWTAuthentication
from .cookies import delete_auth_cookies, set_auth_cookies
from .emails import send_activation_email, send_password_reset_email
from .serializers import (
    LoginSerializer,
    PasswordConfirmSerializer,
    PasswordResetSerializer,
    RegistrationSerializer,
)
from .tokens import account_activation_token
from .utils import (
    activate_user,
    blacklist_refresh_token,
    build_login_data,
    build_registration_data,
    find_active_user,
    get_user_from_uid,
    rotate_refresh_token,
    update_user_password,
)


class RegistrationView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        data = build_registration_data(user)
        send_activation_email(user, request)
        return Response(data, status=status.HTTP_201_CREATED)


class ActivationView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, uidb64, token):
        user = get_user_from_uid(uidb64)
        if user is None:
            return self.invalid_link()
        if not account_activation_token.check_token(user, token):
            return self.invalid_link()
        activate_user(user)
        return Response(
            {"message": "Account successfully activated."},
            status=status.HTTP_200_OK,
        )

    def invalid_link(self):
        return Response(
            {"detail": "Invalid or expired activation link."},
            status=status.HTTP_400_BAD_REQUEST,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        response = Response(
            build_login_data(user),
            status=status.HTTP_200_OK,
        )
        return set_auth_cookies(
            response, str(refresh.access_token), str(refresh)
        )


class CSRFTokenView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response(
            {"csrfToken": get_token(request)},
            status=status.HTTP_200_OK,
        )


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "id": request.user.id,
            "email": request.user.email,
        })


class LogoutView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token = request.COOKIES.get("refresh_token")
        if not token:
            return self.missing_token()
        CookieJWTAuthentication().enforce_csrf(request)
        blacklist_refresh_token(token)
        return self.success_response()

    def missing_token(self):
        return Response(
            {"detail": "Refresh token missing."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    def success_response(self):
        response = Response(
            {
                "detail": (
                    "Logout successful! All tokens will be deleted. "
                    "Refresh token is now invalid."
                )
            },
            status=status.HTTP_200_OK,
        )
        return delete_auth_cookies(response)


class TokenRefreshView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        token = request.COOKIES.get("refresh_token")
        if not token:
            return self.missing_token()
        CookieJWTAuthentication().enforce_csrf(request)
        try:
            refresh = rotate_refresh_token(token)
            return self.success_response(refresh)
        except (TokenError, KeyError, ValueError):
            return self.invalid_token()

    def success_response(self, refresh):
        access_token = str(refresh.access_token)
        response = Response(
            {
                "detail": "Token refreshed",
                "access": access_token,
            },
            status=status.HTTP_200_OK,
        )
        return set_auth_cookies(
            response, access_token, str(refresh)
        )

    def missing_token(self):
        return Response(
            {"detail": "Refresh token missing."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    def invalid_token(self):
        return Response(
            {"detail": "Invalid or expired refresh token."},
            status=status.HTTP_401_UNAUTHORIZED,
        )


class PasswordResetView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = find_active_user(serializer.validated_data["email"])
        if user:
            send_password_reset_email(user, request)
        return Response(
            {
                "detail": "An email has been sent to reset your password."
            },
            status=status.HTTP_200_OK,
        )


class PasswordConfirmView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, uidb64, token):
        user = get_user_from_uid(uidb64)
        if not user or not user.is_active:
            return self.invalid_link()
        if not default_token_generator.check_token(user, token):
            return self.invalid_link()
        serializer = PasswordConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        update_user_password(
            user, serializer.validated_data["new_password"]
        )
        return self.success_response()

    def success_response(self):
        return Response(
            {"detail": "Your Password has been successfully reset."},
            status=status.HTTP_200_OK,
        )

    def invalid_link(self):
        return Response(
            {"detail": "Invalid or expired password reset link."},
            status=status.HTTP_400_BAD_REQUEST,
        )
