import django_rq

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Video
from .tasks import convert_video


@receiver(post_save, sender=Video)
def video_post_save(sender, instance, created, **kwargs):
    """Queue video conversion after a new video is saved."""
    if created and instance.video_file:
        source_path = instance.video_file.path
        video_id = instance.id

        def enqueue_conversions():
            queue = django_rq.get_queue("default")

            for resolution in (480, 720, 1080):
                queue.enqueue(
                    convert_video,
                    source_path,
                    video_id,
                    resolution,
                )

        transaction.on_commit(enqueue_conversions)