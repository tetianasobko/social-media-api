from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()

REGISTER_URL = reverse("user:create")
TOKEN_URL = reverse("user:token_obtain_pair")
REFRESH_URL = reverse("user:token_refresh")
LOGOUT_URL = reverse("user:token_blacklist")


def sample_user(**kwargs):
    defaults = {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpass123",
    }
    defaults.update(kwargs)
    return User.objects.create_user(**defaults)


class UserRegistrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_valid_user(self):
        payload = {
            "email": "newuser@example.com",
            "username": "newuser",
            "password": "secure123",
        }
        res = self.client.post(REGISTER_URL, payload)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", res.data)

    def test_register_duplicate_email(self):
        sample_user()
        payload = {
            "email": "test@example.com",
            "username": "anotheruser",
            "password": "secure123",
        }
        res = self.client.post(REGISTER_URL, payload)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_short_password(self):
        payload = {
            "email": "short@example.com",
            "username": "shortpass",
            "password": "abc",
        }
        res = self.client.post(REGISTER_URL, payload)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)


class TokenAuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = sample_user()

    def test_obtain_token_valid(self):
        res = self.client.post(TOKEN_URL, {"email": "test@example.com", "password": "testpass123"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    def test_obtain_token_wrong_password(self):
        res = self.client.post(TOKEN_URL, {"email": "test@example.com", "password": "wrong"})
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token(self):
        tokens = self.client.post(TOKEN_URL, {"email": "test@example.com", "password": "testpass123"})
        res = self.client.post(REFRESH_URL, {"refresh": tokens.data["refresh"]})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)

    def test_logout_blacklists_refresh_token(self):
        tokens = self.client.post(TOKEN_URL, {"email": "test@example.com", "password": "testpass123"})
        refresh = tokens.data["refresh"]
        res = self.client.post(LOGOUT_URL, {"refresh": refresh})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        res2 = self.client.post(REFRESH_URL, {"refresh": refresh})
        self.assertEqual(res2.status_code, status.HTTP_401_UNAUTHORIZED)
