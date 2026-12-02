from django.db import models

from ExamProject.validators import validate_image
from accounts.models import CustomUser
from equipment.models import Equipment
from objects.models import CelestialObject
from observations.validators import validate_not_future


class ObservationLog(models.Model):
    celestial_object = models.ForeignKey(CelestialObject, on_delete=models.PROTECT)
    date_observed = models.DateTimeField(
        validators=[
            validate_not_future
        ]
    )
    location = models.CharField(
        max_length=100,
        blank=True
    )
    equipment = models.ManyToManyField(Equipment)
    notes = models.TextField(
        max_length=500,
        blank=True
    )
    rating = models.PositiveIntegerField(
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='observations')

    def __str__(self):
        return self.celestial_object.name



class ObservationImage(models.Model):
    observation = models.ForeignKey(
        ObservationLog,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(
        upload_to='observation_images/',
        validators=[validate_image]
    )
    image_width_px = models.PositiveIntegerField(null=True, blank=True)
    image_height_px = models.PositiveIntegerField(null=True, blank=True)
    image_format = models.CharField(max_length=20, null=True, blank=True)
    image_size_mb = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f'{self.observation}'