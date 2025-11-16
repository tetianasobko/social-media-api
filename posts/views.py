from rest_framework import viewsets, mixins

from posts.models import Post
from posts.serializers import PostSerializer, PostListSerializer


class PostViewSet(
    viewsets.GenericViewSet, mixins.CreateModelMixin, mixins.ListModelMixin,
):
    queryset = Post.objects.all()

    def get_serializer_class(self):
        if self.action == "list":
            return PostListSerializer
        return PostSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
