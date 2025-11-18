from rest_framework import viewsets, mixins, status, generics, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from posts.models import Post
from posts.permissions import IsOwnerOrAdmin
from posts.serializers import PostSerializer, PostListSerializer


class PostViewSet(
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = PostSerializer
    queryset = Post.objects.all()
    permission_classes = [IsOwnerOrAdmin]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(
        detail=False,
        methods=["get"],
        permission_classes=[IsAuthenticated],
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