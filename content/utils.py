import re
from pathlib import Path

from django.conf import settings
from django.shortcuts import get_object_or_404

from rest_framework.exceptions import NotFound

from .models import Video


VALID_RESOLUTIONS = ("480p", "720p", "1080p")


def validate_video_request(movie_id, resolution):
    """Check whether the video and resolution are valid."""
    get_object_or_404(Video, id=movie_id)
    if resolution not in VALID_RESOLUTIONS:
        raise NotFound("Invalid resolution.")


def validate_segment(segment):
    """Check whether the segment filename is valid."""
    if not re.fullmatch(r"segment_\d{3,}\.ts", segment):
        raise NotFound("Invalid segment.")


def build_hls_path(movie_id, resolution, filename):
    """Build the path to an HLS file."""
    return (
        Path(settings.MEDIA_ROOT)
        / "hls"
        / str(movie_id)
        / resolution
        / filename
    )


def get_manifest_path(movie_id, resolution):
    """Return the manifest path if the file exists."""
    validate_video_request(movie_id, resolution)
    path = build_hls_path(movie_id, resolution, "index.m3u8")
    if not path.is_file():
        raise NotFound("Manifest not found.")
    return path


def get_segment_path(movie_id, resolution, segment):
    """Return the segment path if the file exists."""
    validate_video_request(movie_id, resolution)
    validate_segment(segment)
    path = build_hls_path(movie_id, resolution, segment)
    if not path.is_file():
        raise NotFound("Segment not found.")
    return path
