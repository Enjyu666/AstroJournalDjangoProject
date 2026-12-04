from django.contrib.auth.models import AbstractUser
from django.db import models

from ExamProject.validators import validate_image
from objects.models import CelestialObject


class CustomUser(AbstractUser):

    email = models.EmailField(unique=True)


class UserProfile(models.Model):

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    location = models.CharField(max_length=50, blank=True)
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(
        blank=True,
        null=True,
        upload_to='user_profile_images/',
        default='media/user_profile_images/profile-placeholder_elu5vf',
        validators=[validate_image]
    )
    is_public = models.BooleanField(default=False)

    favourite_objects = models.ManyToManyField(
        CelestialObject,
        blank=True,
        related_name='favourited_by'
    )

    def __str__(self):
        return f'{self.user.username} ({self.user.email})'