from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from posts.models import Post, PostLike

User = get_user_model()

LIKED_POSTS_URL = reverse("posts:liked_posts")


def sample_user(**kwargs):
    defaults = {"email": "user@example.com", "username": "user", "password": "testpass"}
    defaults.update(kwargs)
    return User.objects.create_user(**defaults)


def sample_post(author, **kwargs):
    defaults = {"content": "Sample post content"}
    defaults.update(kwargs)
    return Post.objects.create(author=author, **defaults)


class UnauthenticatedLikeApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        author = sample_user()
        self.post = sample_post(author=author)

    def test_like_toggle_unauthorized(self):
        url = reverse("posts:posts-like-toggle", args=[self.post.pk])
        res = self.client.post(url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_liked_posts_unauthorized(self):
        res = self.client.get(LIKED_POSTS_URL)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class LikeApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = sample_user()
        self.client.force_authenticate(user=self.user)
        author = sample_user(email="author@example.com", username="author")
        self.post = sample_post(author=author)
        self.like_url = reverse("posts:posts-like-toggle", args=[self.post.pk])

    def test_like_post(self):
        res = self.client.post(self.like_url)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(PostLike.objects.filter(post=self.post, user=self.user).exists())

    def test_unlike_post(self):
        PostLike.objects.create(post=self.post, user=self.user)
        res = self.client.post(self.like_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("unliked", res.data["detail"].lower())
        self.assertFalse(PostLike.objects.filter(post=self.post, user=self.user).exists())

    def test_liked_posts_view_shows_liked_posts(self):
        PostLike.objects.create(post=self.post, user=self.user)
        res = self.client.get(LIKED_POSTS_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["id"], self.post.pk)

    def test_liked_posts_view_empty_when_none_liked(self):
        res = self.client.get(LIKED_POSTS_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 0)
