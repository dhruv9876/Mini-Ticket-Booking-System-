from django.urls import path

from .views import AddSeatsView, EventDetailView, EventListCreateView, EventSearchView

urlpatterns = [
    path("events", EventListCreateView.as_view()),
    path("events/search", EventSearchView.as_view()),
    path("events/<int:pk>", EventDetailView.as_view()),
    path("events/<int:pk>/add-seats", AddSeatsView.as_view()),
]