from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()

ME_URL = reverse("user:manage")
SEARCH_URL = reverse("user:user_search")


def sample_user(**kwargs):
    defaults = {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpass123",
    }
    defaults.update(kwargs)
    return User.objects.create_user(**defaults)


class UnauthenticatedProfileTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_retrieve_profile_unauthorized(self):
        res = self.client.get(ME_URL)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_profile_unauthorized(self):
        res = self.client.patch(ME_URL, {"bio": "Hello"})
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class ManageUserTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = sample_user()
        self.client.force_authenticate(user=self.user)

    def test_retrieve_own_profile(self):
        res = self.client.get(ME_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["email"], self.user.email)
        self.assertEqual(res.data["username"], self.user.username)

    def test_patch_bio(self):
        res = self.client.patch(ME_URL, {"bio": "Hello world"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.bio, "Hello world")

    def test_patch_username(self):
        res = self.client.patch(ME_URL, {"username": "newname"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "newname")


class UserSearchTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        sample_user(email="alice@example.com", username="alice")
        sample_user(email="bob@example.com", username="bob")

    def test_search_by_username(self):
        res = self.client.get(SEARCH_URL, {"search": "alice"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["username"], "alice")

    def test_search_no_match(self):
        res = self.client.get(SEARCH_URL, {"search": "zzz"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 0)

    def test_search_returns_all_when_no_term(self):
        res = self.client.get(SEARCH_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 2)
