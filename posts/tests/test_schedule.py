from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()

SCHEDULE_URL = reverse("posts:schedule_post")


def sample_user(**kwargs):
    defaults = {"email": "user@example.com", "username": "user", "password": "testpass"}
    defaults.update(kwargs)
    return User.objects.create_user(**defaults)


class UnauthenticatedScheduleApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_schedule_post_unauthorized(self):
        future = (timezone.now() + timedelta(hours=1)).isoformat()
        res = self.client.post(SCHEDULE_URL, {"content": "Future post", "schedule_time": future})
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)


class SchedulePostApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = sample_user()
        self.client.force_authenticate(user=self.user)

    def test_schedule_in_past_returns_400(self):
        past = (timezone.now() - timedelta(hours=1)).isoformat()
        res = self.client.post(SCHEDULE_URL, {"content": "Late post", "schedule_time": past})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_schedule_missing_content_returns_400(self):
        future = (timezone.now() + timedelta(hours=1)).isoformat()
        res = self.client.post(SCHEDULE_URL, {"schedule_time": future})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_schedule_missing_time_returns_400(self):
        res = self.client.post(SCHEDULE_URL, {"content": "No time given"})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_schedule_in_future_returns_202(self):
        future = (timezone.now() + timedelta(hours=1)).isoformat()
        res = self.client.post(SCHEDULE_URL, {"content": "Future post", "schedule_time": future})
        self.assertEqual(res.status_code, status.HTTP_202_ACCEPTED)
        self.assertIn("scheduled_for", res.data)
