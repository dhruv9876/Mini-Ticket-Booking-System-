from rest_framework import generics, permissions

from .serializers import EventSerializer


class EventCreateView(generics.CreateAPIView):
    """Admin-only: create a new event."""

    serializer_class = EventSerializer
    permission_classes = [permissions.IsAdminUser]