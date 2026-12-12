from django.conf import settings
from django.db import models
from django.utils import timezone


class Booking(models.Model):
    """A user's reservation of tickets for one event."""

    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings"
    )
    event = models.ForeignKey(
        "events.Event", on_delete=models.CASCADE, related_name="bookings"
    )
    tickets = models.PositiveIntegerField()
    # Ticket price at the time of booking x tickets; later price changes don't affect it.
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    booked_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.CONFIRMED
    )

    class Meta:
        ordering = ["-booked_at", "-id"]

    def can_be_cancelled(self):
        return (
            self.status == self.Status.CONFIRMED
            and self.event.starts_at > timezone.now()
        )