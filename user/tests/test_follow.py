from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from user.models import Connection

User = get_user_model()


def sample_user(**kwargs):
    defaults = {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpass123",
    }
    defaults.update(kwargs)
    return User.objects.create_user(**defaults)


class UnauthenticatedFollowTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.other = sample_user()

    def test_follow_toggle_unauthorized(self):
        url = reverse("user:user-detail-follow-toggle", args=[self.other.pk])
        res = self.client.post(url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class FollowTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = sample_user()
        self.other = sample_user(email="other@example.com", username="otheruser")
        self.client.force_authenticate(user=self.user)
        self.follow_url = reverse("user:user-detail-follow-toggle", args=[self.other.pk])

    def test_follow_user(self):
        res = self.client.post(self.follow_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("Followed", res.data["detail"])
        self.assertTrue(
            Connection.objects.filter(follower=self.user, followee=self.other).exists()
        )

    def test_unfollow_user(self):
        Connection.objects.create(follower=self.user, followee=self.other)
        res = self.client.post(self.follow_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("Unfollowed", res.data["detail"])
        self.assertFalse(
            Connection.objects.filter(follower=self.user, followee=self.other).exists()
        )

    def test_cannot_follow_self(self):
        url = reverse("user:user-detail-follow-toggle", args=[self.user.pk])
        res = self.client.post(url)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_followers(self):
        Connection.objects.create(follower=self.user, followee=self.other)
        url = reverse("user:user-detail-get-followers", args=[self.other.pk])
        res = self.client.get(url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 1)

    def test_get_followings(self):
        Connection.objects.create(follower=self.user, followee=self.other)
        url = reverse("user:user-detail-get-followings", args=[self.user.pk])
        res = self.client.get(url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 1)
