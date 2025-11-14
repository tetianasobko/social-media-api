import os
import pathlib
import uuid

from django.contrib.auth import get_user_model
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext as _


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("The given email must be set")

        username = extra_fields.get("username")
        if not username:
            raise ValueError("The username must be set for registration.")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self._create_user(email, password, **extra_fields)


def profile_image_path(user: "User", filename: str) -> pathlib.Path:
    _, ext = os.path.splitext(filename)
    filename = f"{slugify(user.username)}-{uuid.uuid4()}{ext}"
    return pathlib.Path("upload/users") / pathlib.Path(filename)


class User(AbstractUser):
    username = models.CharField(
        _("username"), max_length=50, unique=True, null=False, blank=False,
    )
    email = models.EmailField(_("email address"), unique=True)
    bio = models.TextField(
        _("bio"),
        max_length=255,
        blank=True,
        null=True,
    )
    profile_image = models.ImageField(
        _("profile image"),
        upload_to=profile_image_path,
        blank=True,
        null=True,
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    objects = UserManager()


class Connection(models.Model):
    follower = models.ForeignKey(
        get_user_model(),
        on_delete=models.CASCADE,
        related_name="followings",
    )

    followee = models.ForeignKey(
        get_user_model(),
        on_delete=models.CASCADE,
        related_name="followers",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("follower", "followee")

    def __str__(self):
        return f"{self.follower.username} follows {self.followee.username}"
