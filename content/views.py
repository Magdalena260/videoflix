from pathlib import Path
import re

from django.conf import settings
from django.http import FileResponse
from django.shortcuts import get_object_or_404

from rest_framework import generics
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from .models import Video
from .serializers import VideoSerializer


class VideoListView(generics.ListAPIView):
    queryset = Video.objects.all().order_by("-created_at")
    serializer_class = VideoSerializer
    permission_classes = [IsAuthenticated]


class VideoManifestView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, movie_id, resolution):
        get_object_or_404(Video, id=movie_id)

        if resolution not in ("480p", "720p", "1080p"):
            raise NotFound("Invalid resolution.")

        manifest_path = (
            Path(settings.MEDIA_ROOT)
            / "hls"
            / str(movie_id)
            / resolution
            / "index.m3u8"
        )

        if not manifest_path.is_file():
            raise NotFound("Manifest not found.")

        return FileResponse(
            manifest_path.open("rb"),
            content_type="application/vnd.apple.mpegurl",
        )


class VideoSegmentView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, movie_id, resolution, segment):
        get_object_or_404(Video, id=movie_id)

        if resolution not in ("480p", "720p", "1080p"):
            raise NotFound("Invalid resolution.")

        if not re.fullmatch(r"segment_\d{3,}\.ts", segment):
            raise NotFound("Invalid segment.")

        segment_path = (
            Path(settings.MEDIA_ROOT)
            / "hls"
            / str(movie_id)
            / resolution
            / segment
        )

        if not segment_path.is_file():
            raise NotFound("Segment not found.")

        return FileResponse(
            segment_path.open("rb"),
            content_type="video/MP2T",
        )