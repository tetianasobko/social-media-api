from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from posts.models import Post

User = get_user_model()

POST_SEARCH_URL = reverse("posts:post_search")


def sample_user(**kwargs):
    defaults = {"email": "user@example.com", "username": "user", "password": "testpass"}
    defaults.update(kwargs)
    return User.objects.create_user(**defaults)


def sample_post(author, **kwargs):
    defaults = {"content": "Sample post content"}
    defaults.update(kwargs)
    return Post.objects.create(author=author, **defaults)


class PostSearchTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.author = sample_user()
        sample_post(author=self.author, content="Hello world #django")
        sample_post(author=self.author, content="Learning #python today")
        sample_post(author=self.author, content="Unrelated content")

    def test_search_endpoint_is_public(self):
        res = self.client.get(POST_SEARCH_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)

    def test_search_by_content(self):
        res = self.client.get(POST_SEARCH_URL, {"search": "Hello"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)

    def test_search_by_hashtag(self):
        res = self.client.get(POST_SEARCH_URL, {"search": "#django"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertIn("#django", res.data["results"][0]["content"])

    def test_search_by_hashtag_no_partial_match(self):
        res = self.client.get(POST_SEARCH_URL, {"search": "#python"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)

    def test_search_no_match_returns_empty(self):
        res = self.client.get(POST_SEARCH_URL, {"search": "zzznomatch"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 0)

    def test_search_returns_all_without_term(self):
        res = self.client.get(POST_SEARCH_URL)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 3)
