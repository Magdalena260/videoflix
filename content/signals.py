from functools import partial

import django_rq

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Video
from .tasks import convert_video


def enqueue_conversions(source_path, video_id):
    """Queue video conversions for all supported resolutions."""
    queue = django_rq.get_queue("default")

    for resolution in (480, 720, 1080):
        queue.enqueue(
            convert_video,
            source_path,
            video_id,
            resolution,
        )


@receiver(post_save, sender=Video)
def video_post_save(sender, instance, created, **kwargs):
    """Schedule video conversion after a new video is saved."""
    if created and instance.video_file:
        callback = partial(
            enqueue_conversions,
            instance.video_file.path,
            instance.id,
        )
        transaction.on_commit(callback)
