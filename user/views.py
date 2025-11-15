from django.contrib.auth import get_user_model
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, mixins, viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from user.models import Connection
from user.serializers import (
    UserSerializer,
    UserDetailSerializer,
    FollowerListSerializer,
    FolloweeListSerializer, UserListSerializer,
)


class CreateUserView(generics.CreateAPIView):
    serializer_class = UserSerializer


class ManageUserView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        return self.request.user


class UserDetailView(
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = UserDetailSerializer
    queryset = get_user_model().objects.all()
    permission_classes = (IsAuthenticated,)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated],
        url_path="follow",
    )
    def follow(self, request, pk=None):
        followee = get_object_or_404(get_user_model(), pk=pk)

        follower = request.user

        if follower == followee:
            return Response(
                {"detail": "You cannot follow yourself."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            Connection.objects.create(follower=follower, followee=followee)

            return Response(
                {"detail": f"Successfully followed {followee.username}."},
                status=status.HTTP_201_CREATED,
            )

    @action(
        detail=True,
        methods=["delete"],
        permission_classes=[IsAuthenticated],
        url_path="unfollow",
    )
    def unfollow(self, request, pk=None):
        followee = get_object_or_404(get_user_model(), pk=pk)

        follower = request.user

        try:
            connection = Connection.objects.get(
                follower=follower,
                followee=followee,
            )
        except Connection.DoesNotExist:
            return Response(
                {
                    "detail": f"You are not currently following {followee.username}."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        connection.delete()

        return Response(
            {"detail": f"Successfully unfollowed {followee.username}."},
            status=status.HTTP_200_OK,
        )

    @action(
        detail=True,
        methods=["get"],
        url_path="followers",
    )
    def get_followers(self, request, pk=None):
        user = get_object_or_404(get_user_model(), pk=pk)

        followers = user.followers.all()

        serializer = FollowerListSerializer(followers, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(
        detail=True,
        methods=["get"],
        url_path="followings",
    )
    def get_followings(self, request, pk=None):
        user = get_object_or_404(get_user_model(), pk=pk)

        followings = user.followings.all()

        serializer = FolloweeListSerializer(followings, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


class UserListView(generics.ListAPIView):
    serializer_class = UserListSerializer
    queryset = get_user_model().objects.all()
    permission_classes = (IsAuthenticated,)
    filter_backends = [filters.SearchFilter]
    search_fields = ["username", "first_name", "last_name"]
