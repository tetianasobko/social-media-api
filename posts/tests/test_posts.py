from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from posts.models import Post
from user.models import Connection

User = get_user_model()

POST_LIST_URL = reverse("posts:posts-list")


def sample_user(**kwargs):
    defaults = {"email": "user@example.com", "username": "user", "password": "testpass"}
    defaults.update(kwargs)
    return User.objects.create_user(**defaults)


def sample_post(author, **kwargs):
    defaults = {"content": "Sample post content"}
    defaults.update(kwargs)
    return Post.objects.create(author=author, **defaults)


class UnauthenticatedPostApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_list_feed_unauthorized(self):
        res = self.client.get(POST_LIST_URL)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_post_unauthorized(self):
        res = self.client.post(POST_LIST_URL, {"content": "Hello"})
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_delete_post_unauthorized(self):
        author = sample_user()
        post = sample_post(author=author)
        url = reverse("posts:posts-detail", args=[post.pk])
        res = self.client.delete(url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class AuthenticatedPostApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = sample_user()
        self.client.force_authenticate(user=self.user)

    def test_create_post(self):
        res = self.client.post(POST_LIST_URL, {"content": "Hello world"})
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.count(), 1)
        self.assertEqual(Post.objects.get().author, self.user)

    def test_feed_shows_only_followed_users_posts(self):
        followed = sample_user(email="followed@example.com", username="followed")
        stranger = sample_user(email="stranger@example.com", username="stranger")
        Connection.objects.create(follower=self.user, followee=followed)
        sample_post(author=followed, content="From followed")
        sample_post(author=stranger, content="From stranger")

        res = self.client.get(POST_LIST_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["content"], "From followed")

    def test_feed_empty_without_following(self):
        other = sample_user(email="other@example.com", username="other")
        sample_post(author=other)

        res = self.client.get(POST_LIST_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 0)

    def test_delete_own_post(self):
        post = sample_post(author=self.user)
        url = reverse("posts:posts-detail", args=[post.pk])
        res = self.client.delete(url)
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Post.objects.filter(pk=post.pk).exists())

    def test_delete_other_post_forbidden(self):
        other = sample_user(email="other@example.com", username="other")
        post = sample_post(author=other)
        url = reverse("posts:posts-detail", args=[post.pk])
        res = self.client.delete(url)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_own_post(self):
        post = sample_post(author=self.user, content="Original")
        url = reverse("posts:posts-detail", args=[post.pk])
        res = self.client.patch(url, {"content": "Updated"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        post.refresh_from_db()
        self.assertEqual(post.content, "Updated")

    def test_update_other_post_forbidden(self):
        other = sample_user(email="other@example.com", username="other")
        post = sample_post(author=other)
        url = reverse("posts:posts-detail", args=[post.pk])
        res = self.client.patch(url, {"content": "Hacked"})
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
