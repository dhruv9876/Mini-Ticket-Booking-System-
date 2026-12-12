from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Booking
from .serializers import BookingSerializer, BookTicketsSerializer
from .services import book_tickets, cancel_booking


class BookEventView(APIView):
    def post(self, request, pk):
        serializer = BookTicketsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = book_tickets(request.user, pk, serializer.validated_data["tickets"])
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class MyBookingsView(generics.ListAPIView):
    serializer_class = BookingSerializer

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).select_related("event")


class CancelBookingView(APIView):
    def post(self, request, pk):
        booking = cancel_booking(request.user, pk)
        return Response(BookingSerializer(booking).data)