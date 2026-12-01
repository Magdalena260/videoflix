from django.http import FileResponse

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from .models import Video
from .serializers import VideoSerializer
from .utils import get_manifest_path, get_segment_path


class VideoListView(generics.ListAPIView):
    """Return all videos ordered by creation date."""

    queryset = Video.objects.all().order_by("-created_at")
    serializer_class = VideoSerializer
    permission_classes = [IsAuthenticated]


class VideoManifestView(APIView):
    """Return the HLS manifest for a selected resolution."""

    permission_classes = [IsAuthenticated]

    def get(self, request, movie_id, resolution):
        path = get_manifest_path(movie_id, resolution)
        return FileResponse(
            path.open("rb"),
            content_type="application/vnd.apple.mpegurl",
        )


class VideoSegmentView(APIView):
    """Return an individual HLS video segment."""

    permission_classes = [IsAuthenticated]

    def get(self, request, movie_id, resolution, segment):
        path = get_segment_path(movie_id, resolution, segment)
        return FileResponse(
            path.open("rb"),
            content_type="video/MP2T",
        )
