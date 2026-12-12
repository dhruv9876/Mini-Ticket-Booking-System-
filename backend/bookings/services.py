from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from events.models import Event

from .models import Booking


def book_tickets(user, event_id, tickets):
    """Reserve `tickets` seats for `user`, atomically."""
    with transaction.atomic():
        # Row lock stops two requests from taking the same last seats
        # (enforced on PostgreSQL; SQLite serialises writes anyway).
        event = get_object_or_404(Event.objects.select_for_update(), pk=event_id)

        if event.starts_at <= timezone.now():
            raise ValidationError({"event": "This event has already started."})
        if tickets > event.seats_available:
            raise ValidationError(
                {"tickets": f"Only {event.seats_available} seat(s) available."}
            )

        event.seats_available -= tickets
        event.save(update_fields=["seats_available"])
        return Booking.objects.create(
            user=user,
            event=event,
            tickets=tickets,
            total_price=event.price * tickets,
        )


def cancel_booking(user, booking_id):
    """Cancel a booking owned by `user` and return its tickets to the event."""
    with transaction.atomic():
        booking = get_object_or_404(Booking.objects.select_for_update(), pk=booking_id)
        if booking.user_id != user.id:
            raise PermissionDenied("You can only cancel your own bookings.")
        if booking.status == Booking.Status.CANCELLED:
            raise ValidationError({"booking": "This booking is already cancelled."})

        event = Event.objects.select_for_update().get(pk=booking.event_id)
        if event.starts_at <= timezone.now():
            raise ValidationError({"booking": "The event has already started."})

        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status"])
        event.seats_available += booking.tickets
        event.save(update_fields=["seats_available"])
        return booking