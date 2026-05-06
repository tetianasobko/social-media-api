from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import generics, mixins, viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from user.models import Connection
from user.serializers import (
    UserSerializer,
    UserDetailSerializer,
    FollowerListSerializer,
    FolloweeListSerializer,
    UserListSerializer,
)


class CreateUserView(generics.CreateAPIView):
    serializer_class = UserSerializer


class ManageUserView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        user_id = self.request.user.id
        return get_user_model().objects.prefetch_related(
            "posts__author", "posts__images", "posts__videos",
        ).get(id=user_id)


class UserDetailViewSet(
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = UserDetailSerializer

    def get_queryset(self):
        return get_user_model().objects.prefetch_related(
            "posts__author", "posts__images", "posts__videos",
        )

    @extend_schema(
        request=None,
        responses={
            200: OpenApiResponse(description="Follow toggled successfully."),
            400: OpenApiResponse(description="Cannot follow yourself."),
        },
        summary="Follow or unfollow a user",
    )
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated],
        url_path="follow_toggle",
    )
    def follow_toggle(self, request, pk=None):
        user_to_follow = get_object_or_404(get_user_model(), pk=pk)
        current_user = request.user

        if user_to_follow == current_user:
            return Response(
                {"detail": "You cannot follow yourself."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        connection, created = Connection.objects.get_or_create(
            follower=current_user,
            followee=user_to_follow,
        )

        if not created:
            connection.delete()
            return Response(
                {"detail": "Unfollowed successfully."},
                status=status.HTTP_200_OK,
            )

        return Response(
            {"detail": "Followed successfully."},
            status=status.HTTP_200_OK,
        )

    @action(
        detail=True,
        methods=["get"],
        url_path="followers",
    )
    def get_followers(self, request, pk=None):
        user = get_object_or_404(get_user_model(), pk=pk)
        followers = user.followers.select_related("follower").all()
        serializer = FollowerListSerializer(followers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(
        detail=True,
        methods=["get"],
        url_path="followings",
    )
    def get_followings(self, request, pk=None):
        user = get_object_or_404(get_user_model(), pk=pk)
        followings = user.followings.select_related("followee").all()
        serializer = FolloweeListSerializer(followings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class UserListView(generics.ListAPIView):
    serializer_class = UserListSerializer
    queryset = get_user_model().objects.all()
    filter_backends = [filters.SearchFilter]
    search_fields = ["username", "first_name", "last_name"]
