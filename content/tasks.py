import subprocess
from pathlib import Path

from django.conf import settings


def create_output_directory(video_id, resolution):
    """Create the output directory for an HLS stream."""
    output_dir = (
        Path(settings.MEDIA_ROOT)
        / "hls"
        / str(video_id)
        / f"{resolution}p"
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def build_ffmpeg_command(source_path, output_dir, resolution):
    """Build the FFmpeg command for HLS conversion."""
    return [
        "ffmpeg", "-y",
        "-i", str(source_path),
        "-vf", f"scale=-2:{resolution}",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-hls_time", "4",
        "-hls_playlist_type", "vod",
        "-hls_segment_filename",
        str(output_dir / "segment_%03d.ts"),
        "-f", "hls", str(output_dir / "index.m3u8"),
    ]


def convert_video(source_path, video_id, resolution):
    """Convert a video into an HLS stream."""
    output_dir = create_output_directory(video_id, resolution)
    command = build_ffmpeg_command(
        source_path, output_dir, resolution
    )
    subprocess.run(command, check=True)
