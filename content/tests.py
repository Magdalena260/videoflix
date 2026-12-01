from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Video
from .signals import enqueue_conversions
from .tasks import convert_video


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

    def create_hls_file(self, filename, data):
        directory = (
            Path(settings.MEDIA_ROOT)
            / "hls"
            / str(self.video.id)
            / "480p"
        )
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / filename
        path.write_bytes(data)
        return path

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

    def test_video_string_representation(self):
        self.assertEqual(str(self.video), "Test Movie")

    def test_manifest_success(self):
        data = b"#EXTM3U\n#EXT-X-ENDLIST\n"
        self.create_hls_file("index.m3u8", data)
        self.client.force_authenticate(user=self.user)
        url = f"/api/video/{self.video.id}/480p/index.m3u8"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response["Content-Type"],
            "application/vnd.apple.mpegurl",
        )
        self.assertEqual(b"".join(response.streaming_content), data)

    def test_segment_success(self):
        data = b"test video segment"
        self.create_hls_file("segment_000.ts", data)
        self.client.force_authenticate(user=self.user)
        url = f"/api/video/{self.video.id}/480p/segment_000.ts/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "video/MP2T")
        self.assertEqual(b"".join(response.streaming_content), data)

    def test_missing_segment(self):
        self.client.force_authenticate(user=self.user)
        url = f"/api/video/{self.video.id}/480p/segment_999.ts/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_segment_unauthenticated(self):
        url = f"/api/video/{self.video.id}/480p/segment_000.ts/"
        response = self.client.get(url)
        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    @patch("content.tasks.subprocess.run")
    def test_video_conversion(self, mock_run):
        convert_video("test.mp4", self.video.id, 480)
        directory = (
            Path(settings.MEDIA_ROOT) / "hls"
            / str(self.video.id) / "480p"
        )
        self.assertTrue(directory.is_dir())
        mock_run.assert_called_once()
        command = mock_run.call_args.args[0]
        self.assertIn("ffmpeg", command)
        self.assertIn("scale=-2:480", command)
        self.assertIn(str(directory / "index.m3u8"), command)
        self.assertTrue(mock_run.call_args.kwargs["check"])

    @patch("content.signals.django_rq.get_queue")
    def test_enqueue_conversions(self, mock_queue):
        enqueue_conversions("test.mp4", self.video.id)
        queue = mock_queue.return_value
        self.assertEqual(queue.enqueue.call_count, 3)
        for resolution in (480, 720, 1080):
            queue.enqueue.assert_any_call(
                convert_video,
                "test.mp4",
                self.video.id,
                resolution,
            )

    @patch("content.signals.enqueue_conversions")
    def test_video_upload_signal(self, mock_enqueue):
        with self.captureOnCommitCallbacks(execute=True):
            video = Video.objects.create(
                title="Upload Test",
                description="Signal test",
                category="Drama",
                video_file="videos/test.mp4",
            )
        mock_enqueue.assert_called_once_with(
            video.video_file.path,
            video.id,
        )
