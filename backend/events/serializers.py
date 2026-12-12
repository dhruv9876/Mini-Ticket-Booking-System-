from rest_framework import serializers

from .models import Event


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = (
            "id", "code", "name", "venue", "category",
            "starts_at", "price", "seats_available",
        )
        read_only_fields = ("id",)