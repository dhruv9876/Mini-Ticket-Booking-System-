from rest_framework import generics, permissions

from .serializers import EventSerializer


class EventCreateView(generics.CreateAPIView):
    """Admin-only: create a new event."""

    serializer_class = EventSerializer
    permission_classes = [permissions.IsAdminUser]

from django.db.models import F
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Event
from .serializers import AddSeatsSerializer, EventSearchSerializer, EventSerializer


def upcoming_events():
    """Events that have not started yet, soonest first."""
    return Event.objects.filter(starts_at__gt=timezone.now())


class EventListCreateView(generics.ListCreateAPIView):
    """GET: any logged-in user lists upcoming events. POST: admin creates one."""

    serializer_class = EventSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        return upcoming_events()


class EventSearchView(generics.ListAPIView):
    """Filter upcoming events by name, venue, category, date and price range."""

    serializer_class = EventSerializer

    def get_queryset(self):
        params = EventSearchSerializer(data=self.request.query_params)
        params.is_valid(raise_exception=True)
        f = params.validated_data

        queryset = upcoming_events()
        if "name" in f:
            queryset = queryset.filter(name__icontains=f["name"])
        if "venue" in f:
            queryset = queryset.filter(venue__icontains=f["venue"])
        if "category" in f:
            queryset = queryset.filter(category=f["category"])
        if "date_from" in f:
            queryset = queryset.filter(starts_at__date__gte=f["date_from"])
        if "date_to" in f:
            queryset = queryset.filter(starts_at__date__lte=f["date_to"])
        if "min_price" in f:
            queryset = queryset.filter(price__gte=f["min_price"])
        if "max_price" in f:
            queryset = queryset.filter(price__lte=f["max_price"])
        return queryset


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET: any logged-in user. PUT/PATCH/DELETE: admin only."""

    queryset = Event.objects.all()
    serializer_class = EventSerializer

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAdminUser()]


class AddSeatsView(APIView):
    """Admin-only: add seats to an event."""

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        event = get_object_or_404(Event, pk=pk)
        serializer = AddSeatsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # F() makes the increment atomic in the database.
        Event.objects.filter(pk=event.pk).update(
            seats_available=F("seats_available") + serializer.validated_data["seats"]
        )
        event.refresh_from_db()
        return Response(EventSerializer(event).data)