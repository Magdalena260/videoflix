from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.middleware.csrf import get_token
from django.test import override_settings
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .tokens import account_activation_token


User = get_user_model()


@override_settings(
    MAILERS={
        "default": {
            "BACKEND": "django.core.mail.backends.locmem.EmailBackend",
        },
    },
)
class AuthenticationTests(APITestCase):
    """Test the authentication API endpoints."""

    def setUp(self):
        self.email = "test@example.com"
        self.password = "VideoflixTest2027!"
        self.user = User.objects.create_user(
            username=self.email,
            email=self.email,
            password=self.password,
            is_active=True,
        )

    def login(self, password):
        return self.client.post(
            "/api/login/",
            {"email": self.email, "password": password},
            format="json",
        )

    def register(self, email):
        return self.client.post(
            "/api/register/",
            {
                "email": email,
                "password": self.password,
                "confirmed_password": self.password,
            },
            format="json",
        )

    def get_uid(self):
        return urlsafe_base64_encode(force_bytes(self.user.pk))

    def csrf_post(self, url, data=None):
        response = self.client.get("/api/csrf/")
        return self.client.post(
            url,
            data or {},
            format="json",
            HTTP_X_CSRFTOKEN=response.data["csrfToken"],
        )

    def test_login_success(self):
        response = self.login(self.password)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["detail"], "Login successful")

    def test_login_wrong_password(self):
        response = self.login("WrongPassword!")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_inactive_user(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        response = self.login(self.password)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_sets_cookies(self):
        response = self.login(self.password)
        self.assertIn("access_token", response.cookies)
        self.assertIn("refresh_token", response.cookies)
        self.assertTrue(response.cookies["access_token"]["httponly"])
        self.assertTrue(response.cookies["refresh_token"]["httponly"])

    def test_unauthenticated_user(self):
        response = self.client.get("/api/me/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user(self):
        self.login(self.password)
        response = self.client.get("/api/me/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], self.email)

    def test_registration_success(self):
        response = self.register("new@example.com")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="new@example.com")
        self.assertFalse(user.is_active)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("token", response.data)

    def test_registration_duplicate_email(self):
        response = self.register(self.email)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_password_mismatch(self):
        response = self.client.post(
            "/api/register/",
            {
                "email": "new@example.com",
                "password": self.password,
                "confirmed_password": "DifferentPassword!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_activation_success(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        token = account_activation_token.make_token(self.user)
        url = f"/api/activate/{self.get_uid()}/{token}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_activation_invalid_token(self):
        url = f"/api/activate/{self.get_uid()}/invalid-token/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_password_reset_email(self):
        response = self.client.post(
            "/api/password_reset/",
            {"email": self.email},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 1)

    def test_password_reset_unknown_email(self):
        response = self.client.post(
            "/api/password_reset/",
            {"email": "unknown@example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 0)

    def confirm_password(self, token):
        return self.client.post(
            f"/api/password_confirm/{self.get_uid()}/{token}/",
            {
                "new_password": "NewVideoflix2027!",
                "confirm_password": "NewVideoflix2027!",
            },
            format="json",
        )

    def test_password_confirm_success(self):
        token = default_token_generator.make_token(self.user)
        response = self.confirm_password(token)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewVideoflix2027!"))
        self.assertFalse(self.user.check_password(self.password))

    def test_password_confirm_invalid_token(self):
        response = self.confirm_password("invalid-token")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_password_confirm_token_reuse(self):
        token = default_token_generator.make_token(self.user)
        self.confirm_password(token)
        response = self.confirm_password(token)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_logout_success(self):
        self.login(self.password)
        response = self.csrf_post("/api/logout/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.cookies["access_token"]["max-age"], 0)
        self.assertEqual(response.cookies["refresh_token"]["max-age"], 0)

    def test_logout_missing_token(self):
        response = self.client.post("/api/logout/")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_token_refresh_success(self):
        self.login(self.password)
        response = self.csrf_post("/api/token/refresh/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("access_token", response.cookies)

    def test_token_refresh_missing(self):
        response = self.client.post("/api/token/refresh/")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_token_refresh_invalid(self):
        self.client.cookies["refresh_token"] = "invalid-token"
        response = self.csrf_post("/api/token/refresh/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_blacklisted_refresh_token(self):
        refresh = RefreshToken.for_user(self.user)
        token = str(refresh)
        refresh.blacklist()
        self.client.cookies["refresh_token"] = token
        response = self.csrf_post("/api/token/refresh/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
