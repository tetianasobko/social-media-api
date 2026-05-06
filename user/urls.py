from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenBlacklistView,
)

from user.views import (
    CreateUserView,
    ManageUserView,
    UserListView,
    UserDetailViewSet,
)

router = DefaultRouter()
router.register("", UserDetailViewSet, basename="user-detail")

urlpatterns = [
    path("register/", CreateUserView.as_view(), name="create"),
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("logout/", TokenBlacklistView.as_view(), name="token_blacklist"),
    path("me/", ManageUserView.as_view(), name="manage"),
    path("search/", UserListView.as_view(), name="user_search"),
    path("", include(router.urls))
]

app_name = "user"