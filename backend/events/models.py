from django.core.validators import MinValueValidator
from django.db import models


class Event(models.Model):
    """A bookable event with a limited number of seats."""

    class Category(models.TextChoices):
        CONCERT = "concert", "Concert"
        CONFERENCE = "conference", "Conference"
        SPORTS = "sports", "Sports"
        THEATRE = "theatre", "Theatre"

    code = models.CharField(
        max_length=30,
        unique=True,
        error_messages={"unique": "An event with this code already exists."},
    )
    name = models.CharField(max_length=200)
    venue = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=Category.choices)
    starts_at = models.DateTimeField()
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    seats_available = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["starts_at"]

    def __str__(self):
        return f"{self.code} - {self.name}"