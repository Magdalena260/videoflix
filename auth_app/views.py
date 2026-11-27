
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.middleware.csrf import get_token
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode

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


class RegistrationView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()
        token = account_activation_token.make_token(user)

        send_activation_email(user, request)

        return Response(
            {
                "user": {
                    "id": user.id,
                    "email": user.email,
                },
                "token": token,
            },
            status=status.HTTP_201_CREATED,
        )


class ActivationView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, uidb64, token):
        try:
            user_id = force_str(urlsafe_base64_decode(uidb64))
            user = get_user_model().objects.get(pk=user_id)
        except (ValueError, TypeError, OverflowError):
            return self.invalid_link()
        except get_user_model().DoesNotExist:
            return self.invalid_link()

        if not account_activation_token.check_token(user, token):
            return self.invalid_link()

        user.is_active = True
        user.save(update_fields=["is_active"])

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

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)

        response = Response(
            {
                "detail": "Login successful",
                "user": {
                    "id": user.id,
                    "username": user.username,
                },
            },
            status=status.HTTP_200_OK,
        )

        return set_auth_cookies(
            response,
            str(refresh.access_token),
            str(refresh),
        )


class CSRFTokenView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        csrf_token = get_token(request)

        return Response(
            {"csrfToken": csrf_token},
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
        refresh_token = request.COOKIES.get("refresh_token")

        if not refresh_token:
            return Response(
                {"detail": "Refresh token missing."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        CookieJWTAuthentication().enforce_csrf(request)

        try:
            RefreshToken(refresh_token).blacklist()
        except TokenError:
            pass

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
            return Response(
                {"detail": "Refresh token missing."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        CookieJWTAuthentication().enforce_csrf(request)

        try:
            return self.refresh_tokens(token)
        except (TokenError, KeyError, ValueError):
            return self.invalid_token()

    def refresh_tokens(self, token):
        old_refresh = RefreshToken(token)
        user = get_user_model().objects.filter(
            pk=old_refresh["user_id"],
            is_active=True,
        ).first()

        if user is None:
            return self.invalid_token()

        old_refresh.blacklist()
        new_refresh = RefreshToken.for_user(user)
        access_token = str(new_refresh.access_token)

        response = Response(
            {
                "detail": "Token refreshed",
                "access": access_token,
            },
            status=status.HTTP_200_OK,
        )

        return set_auth_cookies(
            response,
            access_token,
            str(new_refresh),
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

        email = serializer.validated_data["email"]

        user = get_user_model().objects.filter(
            email__iexact=email,
            is_active=True,
        ).first()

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
        try:
            user_id = force_str(urlsafe_base64_decode(uidb64))
            user = get_user_model().objects.get(
                pk=user_id,
                is_active=True,
            )
        except (ValueError, TypeError, OverflowError):
            return self.invalid_link()
        except get_user_model().DoesNotExist:
            return self.invalid_link()

        if not default_token_generator.check_token(user, token):
            return self.invalid_link()

        serializer = PasswordConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user.set_password(
            serializer.validated_data["new_password"]
        )
        user.save(update_fields=["password"])

        return Response(
            {
                "detail": "Your Password has been successfully reset."
            },
            status=status.HTTP_200_OK,
        )

    def invalid_link(self):
        return Response(
            {"detail": "Invalid or expired password reset link."},
            status=status.HTTP_400_BAD_REQUEST,
        )
