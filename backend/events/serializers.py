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

class EventSearchSerializer(serializers.Serializer):
    """Validates the query parameters of the search endpoint."""

    name = serializers.CharField(required=False)
    venue = serializers.CharField(required=False)
    category = serializers.ChoiceField(choices=Event.Category.choices, required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    min_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    max_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)


class AddSeatsSerializer(serializers.Serializer):
    seats = serializers.IntegerField(min_value=1)