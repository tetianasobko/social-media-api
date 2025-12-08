from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers

from posts.views import (
    PostViewSet,
    PostListView,
    PostCommentViewSet,
    SchedulePostView,
    LikedPostsView,
)

router = DefaultRouter()
router.register("", PostViewSet, basename="posts")

posts_router = routers.NestedDefaultRouter(router, "", lookup="post")
posts_router.register("comments", PostCommentViewSet, basename="post-comments")

urlpatterns = [
    path("search/", PostListView.as_view(), name="post_search"),
    path("liked_posts/", LikedPostsView.as_view(), name="liked_posts"),
    path("schedule_post/", SchedulePostView.as_view(), name="schedule_post"),
    path("", include(router.urls)),
    path("", include(posts_router.urls)),
]

app_name = "posts"
