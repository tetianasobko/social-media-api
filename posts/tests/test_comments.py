from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from posts.models import Post, PostComment

User = get_user_model()


def sample_user(**kwargs):
    defaults = {"email": "user@example.com", "username": "user", "password": "testpass"}
    defaults.update(kwargs)
    return User.objects.create_user(**defaults)


def sample_post(author, **kwargs):
    defaults = {"content": "Sample post content"}
    defaults.update(kwargs)
    return Post.objects.create(author=author, **defaults)


def sample_comment(post, author, **kwargs):
    defaults = {"content": "Sample comment"}
    defaults.update(kwargs)
    return PostComment.objects.create(post=post, author=author, **defaults)


class UnauthenticatedCommentApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        author = sample_user()
        self.post = sample_post(author=author)
        self.comments_url = reverse("posts:post-comments-list", args=[self.post.pk])

    def test_create_comment_unauthorized(self):
        res = self.client.post(self.comments_url, {"content": "Nice post"})
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class CommentApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = sample_user()
        self.client.force_authenticate(user=self.user)
        self.post = sample_post(author=self.user)
        self.comments_url = reverse("posts:post-comments-list", args=[self.post.pk])

    def test_list_comments(self):
        sample_comment(post=self.post, author=self.user, content="First comment")
        sample_comment(post=self.post, author=self.user, content="Second comment")
        res = self.client.get(self.comments_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 2)

    def test_create_comment(self):
        res = self.client.post(self.comments_url, {"content": "Nice post"})
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(PostComment.objects.filter(post=self.post, author=self.user).exists())

    def test_delete_own_comment(self):
        comment = sample_comment(post=self.post, author=self.user)
        url = reverse("posts:post-comments-detail", args=[self.post.pk, comment.pk])
        res = self.client.delete(url)
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(PostComment.objects.filter(pk=comment.pk).exists())

    def test_delete_other_comment_forbidden(self):
        other = sample_user(email="other@example.com", username="other")
        comment = sample_comment(post=self.post, author=other)
        url = reverse("posts:post-comments-detail", args=[self.post.pk, comment.pk])
        res = self.client.delete(url)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_own_comment(self):
        comment = sample_comment(post=self.post, author=self.user, content="Original")
        url = reverse("posts:post-comments-detail", args=[self.post.pk, comment.pk])
        res = self.client.patch(url, {"content": "Updated"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        comment.refresh_from_db()
        self.assertEqual(comment.content, "Updated")

    def test_update_other_comment_forbidden(self):
        other = sample_user(email="other@example.com", username="other")
        comment = sample_comment(post=self.post, author=other)
        url = reverse("posts:post-comments-detail", args=[self.post.pk, comment.pk])
        res = self.client.patch(url, {"content": "Hacked"})
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
