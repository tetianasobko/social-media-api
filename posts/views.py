from django.shortcuts import get_object_or_404
from rest_framework import viewsets, mixins, status, generics, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from posts.models import Post, PostComment
from posts.permissions import IsOwnerOrAdmin
from posts.serializers import (
    PostSerializer,
    PostListSerializer,
    PostCommentSerializer,
    PostCommentListSerializer,
)


class PostViewSet(
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = PostSerializer
    queryset = Post.objects.all()
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ["destroy", "update", "partial_update"]:
            return [IsAuthenticated(), IsOwnerOrAdmin()]

        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(
        detail=False,
        methods=["get"],
        url_path="feed",
    )
    def feed(self, request):
        user = request.user
        followee_ids = user.followings.values_list(
            "followee_id", flat=True,
        )

        posts = Post.objects.filter(author_id__in=followee_ids).order_by(
            "-created_at",
        )

        serializer = PostListSerializer(posts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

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

    @action(
        detail=False,
        methods=["get"],
        url_path="liked_posts",
    )
    def liked_posts(self, request):
        user = request.user
        liked_posts = Post.objects.filter(likes__user=user).order_by(
            "-likes__created_at",
        )

        serializer = PostListSerializer(liked_posts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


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

        return queryset


class PostCommentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = PostComment.objects.all()
    permission_classes = [IsOwnerOrAdmin]

    def get_serializer_class(self):
        if self.action == "list":
            return PostCommentListSerializer
        return PostCommentSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        post_pk = self.kwargs.get("post_pk")
        if post_pk:
            queryset = queryset.filter(post__pk=post_pk)
        return queryset

    def perform_create(self, serializer):
        post = get_object_or_404(Post, pk=self.kwargs["post_pk"])
        serializer.save(post=post, author=self.request.user)
