from rest_framework import viewsets, mixins

from posts.models import Post
from posts.permissions import IsOwnerOrAdmin
from posts.serializers import PostSerializer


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
