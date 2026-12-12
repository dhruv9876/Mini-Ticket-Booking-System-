from rest_framework import serializers

from .models import Booking


class BookTicketsSerializer(serializers.Serializer):
    tickets = serializers.IntegerField(min_value=1)


class BookingSerializer(serializers.ModelSerializer):
    event_code = serializers.CharField(source="event.code", read_only=True)
    event_name = serializers.CharField(source="event.name", read_only=True)
    event_venue = serializers.CharField(source="event.venue", read_only=True)
    event_starts_at = serializers.DateTimeField(source="event.starts_at", read_only=True)
    can_cancel = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = (
            "id", "event", "event_code", "event_name", "event_venue",
            "event_starts_at", "tickets", "total_price", "booked_at",
            "status", "can_cancel",
        )

    def get_can_cancel(self, booking):
        return booking.can_be_cancelled()