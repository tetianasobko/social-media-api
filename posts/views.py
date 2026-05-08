from django.db.models import Count
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import viewsets, mixins, status, generics, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from posts.models import Post, PostComment
from posts.permissions import IsOwnerOrAdmin
from posts.serializers import (
    PostSerializer,
    PostListSerializer,
    PostCommentSerializer,
    PostCommentListSerializer,
    ScheduledPostSerializer,
)
from posts.utils import save_temp_file

from posts.tasks import create_post_at_schedule


class PostViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = PostSerializer
    queryset = Post.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == "list":
            return PostListSerializer
        return PostSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        if self.action == "list":
            user = self.request.user
            followee_ids = user.followings.values_list(
                "followee_id", flat=True,
            )
            queryset = queryset.filter(author_id__in=followee_ids).order_by(
                "-created_at",
            ).select_related("author").prefetch_related(
                "images", "videos",
            ).annotate(
                likes_count=Count("likes"), comments_count=Count("comments"),
            )

        return queryset

    def get_permissions(self):
        if self.action in ["destroy", "update", "partial_update"]:
            return [IsAuthenticated(), IsOwnerOrAdmin()]

        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @extend_schema(
        request=None,
        responses={
            200: OpenApiResponse(description="Post unliked."),
            201: OpenApiResponse(description="Post liked."),
        },
        summary="Toggle like on a post",
    )
    @action(
        detail=True,
        methods=["post"],
        url_path="like_toggle",
    )
    def like_toggle(self, request, pk=None):
        post = self.get_object()
        user = request.user

        like_instance = post.likes.filter(user=user).first()

        if like_instance:
            like_instance.delete()
            return Response(
                {"detail": "Post unliked."},
                status=status.HTTP_200_OK,
            )
        else:
            post.likes.create(user=user)
            return Response(
                {"detail": "Post liked."},
                status=status.HTTP_201_CREATED,
            )


class LikedPostsView(generics.ListAPIView):
    serializer_class = PostListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Post.objects.filter(likes__user=user).order_by(
            "-likes__created_at",
        ).select_related("author").prefetch_related(
            "images", "videos",
        ).annotate(
            likes_count=Count("likes"), comments_count=Count("comments"),
        )


class PostListView(generics.ListAPIView):
    serializer_class = PostListSerializer
    queryset = Post.objects.all()
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ["content", "author__username"]

    def get_queryset(self):
        queryset = super().get_queryset()
        search_term = self.request.query_params.get("search", None)

        if search_term and search_term.startswith("#"):
            hashtag = search_term[1:]
            return queryset.filter(content__regex=r"#{}\b".format(hashtag))

        return queryset.select_related("author").prefetch_related(
            "images", "videos",
        )


class SchedulePostView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=ScheduledPostSerializer,
        responses={
            202: OpenApiResponse(description="Post scheduled successfully."),
            400: OpenApiResponse(description="Validation error or schedule time in the past."),
        },
        summary="Schedule a post for future publication",
    )
    def post(self, request, *args, **kwargs):
        serializer = ScheduledPostSerializer(data=request.data)

        if serializer.is_valid():
            data = serializer.validated_data
            schedule_time = data.get("schedule_time")

            if schedule_time <= timezone.now():
                return Response(
                    {"error": "Schedule time must be in the future"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            images = data.get("images", [])
            videos = data.get("videos", [])

            image_paths = [
                save_temp_file(img, "staging/images") for img in images
            ]
            video_paths = [
                save_temp_file(vid, "staging/videos") for vid in videos
            ]

            create_post_at_schedule.apply_async(
                kwargs={
                    "content": data["content"],
                    "author_id": request.user.id,
                    "image_paths": image_paths,
                    "video_paths": video_paths
                },
                eta=schedule_time,
            )

            return Response(
                {
                    "message": "Post scheduled successfully.",
                    "scheduled_for": schedule_time
                }, status=status.HTTP_202_ACCEPTED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PostCommentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = PostComment.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]

    def get_serializer_class(self):
        if self.action == "list":
            return PostCommentListSerializer
        return PostCommentSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        post_pk = self.kwargs.get("post_pk")
        if post_pk:
            queryset = queryset.filter(post__pk=post_pk)
        return queryset.select_related("author")

    def perform_create(self, serializer):
        post = get_object_or_404(Post, pk=self.kwargs["post_pk"])
        serializer.save(post=post, author=self.request.user)
