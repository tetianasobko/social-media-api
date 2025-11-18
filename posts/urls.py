from django.urls import path, include
from rest_framework.routers import DefaultRouter

from posts.views import PostViewSet, PostListView

router = DefaultRouter()
router.register("", PostViewSet, basename="posts")

urlpatterns = [
    path("search/", PostListView.as_view(), name="post_search"),
    path("", include(router.urls), name="posts"),
]

app_name = "posts"
