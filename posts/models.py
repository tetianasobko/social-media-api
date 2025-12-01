import os
import pathlib
import uuid

from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.text import slugify


class Post(models.Model):
    author = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        related_name="posts",
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Post by {self.author.username} at {self.created_at}"


def post_image_path(post_image: "PostImage", filename: str) -> pathlib.Path:
    _, ext = os.path.splitext(filename)
    filename = f"{slugify(post_image.post.author.username)}-{uuid.uuid4()}{ext}"
    return pathlib.Path("upload/post_images") / pathlib.Path(filename)


class PostImage(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(
        upload_to=post_image_path,
        validators=[
            FileExtensionValidator(
                allowed_extensions=["jpg", "jpeg", "png"],
            )
        ],
    )

    def __str__(self):
        return f"Image for Post ID {self.post.id}"


def post_video_path(post_video: "PostVideo", filename: str) -> pathlib.Path:
    _, ext = os.path.splitext(filename)
    filename = f"{slugify(post_video.post.author.username)}-{uuid.uuid4()}{ext}"
    return pathlib.Path("upload/post_videos") / pathlib.Path(filename)


class PostVideo(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="videos",
    )
    video = models.FileField(
        upload_to=post_video_path,
        validators=[FileExtensionValidator(allowed_extensions=["mp4", "mov"])],
    )

    def __str__(self):
        return f"Video for Post ID {self.post.id}"


class PostLike(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="likes",
    )
    user = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        related_name="likes",
    )
    created_at = models.DateTimeField(auto_now_add=True)


class PostComment(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        related_name="comments",
    )
    content = models.TextField(
        max_length=500,
        null=False,
        blank=False,
    )
    created_at = models.DateTimeField(auto_now_add=True)
