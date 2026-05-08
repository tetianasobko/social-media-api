from django.core.files import File
from django.core.files.storage import default_storage

from posts.models import Post, PostImage, PostVideo

from celery import shared_task


@shared_task
def create_post_at_schedule(content, author_id, image_paths, video_paths):
    post = Post.objects.create(
        content=content,
        author_id=author_id
    )

    for path in image_paths:
        if default_storage.exists(path):
            with default_storage.open(path) as f:
                post_image = PostImage(post=post)
                post_image.image.save(path.split("/")[-1], File(f))
                post_image.save()

            default_storage.delete(path)

    for path in video_paths:
        if default_storage.exists(path):
            with default_storage.open(path) as f:
                post_video = PostVideo(post=post)
                post_video.video.save(path.split("/")[-1], File(f))
                post_video.save()

            default_storage.delete(path)

    return post.id
