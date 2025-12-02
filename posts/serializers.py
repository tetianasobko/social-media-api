from django.db import transaction
from rest_framework import serializers

from posts.models import Post, PostImage, PostVideo, PostComment


class PostImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostImage
        fields = ("image",)


class PostVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostVideo
        fields = ("video",)


class PostSerializer(serializers.ModelSerializer):
    images = PostImageSerializer(many=True, required=False)
    videos = PostVideoSerializer(many=True, required=False)

    class Meta:
        model = Post
        fields = (
            "id",
            "content",
            "images",
            "videos",
            "created_at",
            "updated_at"
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def create(self, validated_data):
        with transaction.atomic():
            images_data = validated_data.pop("images", None)
            videos_data = validated_data.pop("videos", None)
            post = Post.objects.create(**validated_data)

            for image_data in images_data:
                PostImage.objects.create(post=post, **image_data)

            for video_data in videos_data:
                PostVideo.objects.create(post=post, **video_data)

            return post


class PostListSerializer(PostSerializer):
    author = serializers.SerializerMethodField()
    likes_count = serializers.IntegerField(read_only=True)
    comments_count = serializers.IntegerField(read_only=True)

    class Meta(PostSerializer.Meta):
        fields = (
            "id",
            "author",
            "content",
            "images",
            "videos",
            "created_at",
            "likes_count",
            "comments_count",
        )
        read_only_fields = ("id", "author", "created_at")

    def get_author(self, obj):
        from user.serializers import UserListSerializer

        return UserListSerializer(obj.author).data


class ScheduledPostSerializer(serializers.Serializer):
    content = serializers.CharField()
    schedule_time = serializers.DateTimeField()

    images = serializers.ListField(
        child=serializers.ImageField(), required=False,
    )
    videos = serializers.ListField(
        child=serializers.FileField(), required=False,
    )


class PostCommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostComment
        fields = (
            "id",
            "content",
        )


class PostCommentListSerializer(PostCommentSerializer):
    author = serializers.SerializerMethodField()

    class Meta(PostCommentSerializer.Meta):
        fields = (
            "id",
            "author",
            "content",
            "created_at",
        )
        read_only_fields = ("id", "author", "created_at")

    def get_author(self, obj):
        from user.serializers import UserListSerializer

        return UserListSerializer(obj.author).data
