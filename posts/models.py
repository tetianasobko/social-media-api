import os
import pathlib
import uuid

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils.text import slugify


class Post(models.Model):
    author = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        related_name="posts",
    )
    content = models.TextField(max_length=1000, null=False, blank=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @staticmethod
    def validate_content(text: str, images_count: int, videos_count: int, error_to_raise) -> None:
        if len(text) > 1000:
            raise error_to_raise("Content exceeds maximum length of 1000 characters.")

        if images_count > 10:
            raise error_to_raise("A post can have a maximum of 10 images.")

        if videos_count > 10:
            raise error_to_raise("A post can have a maximum of 10 videos.")

    def clean(self):
        images_count = self.images.count()
        videos_count = self.videos.count()
        Post.validate_content(
            self.content, images_count, videos_count, ValidationError
        )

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

    @staticmethod
    def validate_image_size(image: models.ImageField, error_to_raise) -> None:
        if image.size > 1024 * 1024 * 5:
            raise error_to_raise("Image exceeds maximum size of 5MB.")

    def clean(self):
        PostImage.validate_image_size(self.image, ValidationError)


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

    @staticmethod
    def validate_video_size(video: models.FileField, error_to_raise) -> None:
        if video.size > 1024 * 1024 * 50:
            raise error_to_raise("Video exceeds maximum size of 50MB.")

    def clean(self):
        PostVideo.validate_video_size(self.video, ValidationError)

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

    class Meta:
        unique_together = ("post", "user")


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
