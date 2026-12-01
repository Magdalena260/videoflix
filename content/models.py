from django.db import models


class Video(models.Model):
    """Store video metadata and uploaded media files."""

    created_at = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to="thumbnails/")
    category = models.CharField(max_length=100)
    video_file = models.FileField(upload_to="videos/")

    def __str__(self):
        """Return the video title."""
        return self.title
