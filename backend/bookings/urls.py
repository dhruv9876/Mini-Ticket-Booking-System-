from django.urls import path

from .views import BookEventView, CancelBookingView, MyBookingsView

urlpatterns = [
    path("events/<int:pk>/book", BookEventView.as_view()),
    path("bookings/me", MyBookingsView.as_view()),
    path("bookings/<int:pk>/cancel", CancelBookingView.as_view()),
]