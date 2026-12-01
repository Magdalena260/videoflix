from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase


User = get_user_model()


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

    def test_login_success(self):
        response = self.login(self.password)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["detail"], "Login successful")

    def test_login_wrong_password(self):
        response = self.login("WrongPassword!")
        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_login_inactive_user(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        response = self.login(self.password)
        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_login_sets_cookies(self):
        response = self.login(self.password)
        self.assertIn("access_token", response.cookies)
        self.assertIn("refresh_token", response.cookies)
        self.assertTrue(response.cookies["access_token"]["httponly"])
        self.assertTrue(response.cookies["refresh_token"]["httponly"])

    def test_unauthenticated_user(self):
        response = self.client.get("/api/me/")
        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_authenticated_user(self):
        self.login(self.password)
        response = self.client.get("/api/me/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], self.email)
