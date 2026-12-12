from datetime import timedelta

import factory
from django.utils import timezone

from events.models import Event


class EventFactory(factory.django.DjangoModelFactory):
    """Builds a valid, upcoming event. Override any field per test."""

    class Meta:
        model = Event

    code = factory.Sequence(lambda n: f"EVT-{n:04d}")
    name = factory.Sequence(lambda n: f"Event {n}")
    venue = "Main Hall"
    category = Event.Category.CONCERT
    starts_at = factory.LazyFunction(lambda: timezone.now() + timedelta(days=7))
    price = 500
    seats_available = 100