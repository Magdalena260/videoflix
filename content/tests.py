from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Video


User = get_user_model()


class VideoTests(APITestCase):
    """Test video endpoints and access permissions."""

    def setUp(self):
        media_dir = TemporaryDirectory()
        self.addCleanup(media_dir.cleanup)
        self.enterContext(self.settings(MEDIA_ROOT=media_dir.name))
        self.user = User.objects.create_user(
            username="video@example.com",
            password="VideoflixTest2027!",
        )
        self.video = Video.objects.create(
            title="Test Movie",
            description="Test description",
            thumbnail="thumbnails/test.jpg",
            category="Drama",
        )

    def test_video_list_unauthenticated(self):
        response = self.client.get("/api/video/")
        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_video_list_authenticated(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/video/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["title"], "Test Movie")

    def test_video_category(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/video/")
        self.assertEqual(response.data[0]["category"], "Drama")

    def test_manifest_unauthenticated(self):
        url = f"/api/video/{self.video.id}/480p/index.m3u8"
        response = self.client.get(url)
        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_invalid_resolution(self):
        self.client.force_authenticate(user=self.user)
        url = f"/api/video/{self.video.id}/999p/index.m3u8"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_missing_manifest(self):
        self.client.force_authenticate(user=self.user)
        url = f"/api/video/{self.video.id}/480p/index.m3u8"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_invalid_segment(self):
        self.client.force_authenticate(user=self.user)
        url = f"/api/video/{self.video.id}/480p/invalid.ts"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_missing_video(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/video/99999/480p/index.m3u8")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
