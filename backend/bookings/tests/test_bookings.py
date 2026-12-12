from datetime import timedelta
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from events.tests.factories import EventFactory

pytestmark = pytest.mark.django_db
User = get_user_model()

ME = "/api/bookings/me"


def book_url(event):
    return f"/api/events/{event.id}/book"


def cancel_url(booking):
    return f"/api/bookings/{booking.id}/cancel"


def make_booking(user, event, tickets=2, status="confirmed"):
    # Lazy import so a missing model fails the test (red) instead of collection.
    from bookings.models import Booking

    return Booking.objects.create(
        user=user, event=event, tickets=tickets,
        total_price=event.price * tickets, status=status,
    )


def booking_count():
    from bookings.models import Booking

    return Booking.objects.count()


@pytest.fixture
def other_user(db):
    return User.objects.create_user("bob", "bob@x.com", "StrongPass123")


@pytest.fixture
def other_client(other_user):
    client = APIClient()
    client.force_authenticate(other_user)
    return client


# ---------- booking ----------
def test_booking_requires_login(api_client):
    event = EventFactory()
    assert api_client.post(book_url(event), {"tickets": 1}, format="json").status_code == 401


def test_successful_booking_reduces_seats_and_stores_record(user_client, regular_user):
    event = EventFactory(price=500, seats_available=10)
    res = user_client.post(book_url(event), {"tickets": 3}, format="json")
    assert res.status_code == 201
    assert Decimal(res.data["total_price"]) == Decimal("1500.00")
    assert res.data["status"] == "confirmed"
    event.refresh_from_db()
    assert event.seats_available == 7

    from bookings.models import Booking

    booking = Booking.objects.get()
    assert booking.user == regular_user
    assert booking.event == event
    assert booking.tickets == 3
    assert booking.booked_at is not None


def test_booking_all_remaining_seats_is_allowed(user_client):
    event = EventFactory(seats_available=4)
    assert user_client.post(book_url(event), {"tickets": 4}, format="json").status_code == 201
    event.refresh_from_db()
    assert event.seats_available == 0


@pytest.mark.parametrize("bad", [0, -1, "abc", 2.5, None])
def test_invalid_ticket_counts_are_rejected(user_client, bad):
    event = EventFactory(seats_available=10)
    res = user_client.post(book_url(event), {"tickets": bad}, format="json")
    assert res.status_code == 400
    event.refresh_from_db()
    assert event.seats_available == 10
    assert booking_count() == 0


def test_cannot_book_more_than_available_seats(user_client):
    event = EventFactory(seats_available=2)
    res = user_client.post(book_url(event), {"tickets": 3}, format="json")
    assert res.status_code == 400
    event.refresh_from_db()
    assert event.seats_available == 2
    assert booking_count() == 0


def test_cannot_book_sold_out_event(user_client):
    event = EventFactory(seats_available=0)
    assert user_client.post(book_url(event), {"tickets": 1}, format="json").status_code == 400


def test_cannot_book_past_event(user_client):
    event = EventFactory(starts_at=timezone.now() - timedelta(hours=1), seats_available=10)
    res = user_client.post(book_url(event), {"tickets": 1}, format="json")
    assert res.status_code == 400
    event.refresh_from_db()
    assert event.seats_available == 10


def test_booking_unknown_event_is_404(user_client):
    assert user_client.post("/api/events/9999/book", {"tickets": 1}, format="json").status_code == 404


def test_total_price_uses_price_at_time_of_booking(user_client):
    event = EventFactory(price=100)
    user_client.post(book_url(event), {"tickets": 2}, format="json")
    event.price = 999
    event.save()
    res = user_client.get(ME)
    assert Decimal(res.data[0]["total_price"]) == Decimal("200.00")


# ---------- my bookings ----------
def test_my_bookings_requires_login(api_client):
    assert api_client.get(ME).status_code == 401


def test_my_bookings_lists_only_own_newest_first(user_client, regular_user, other_user):
    first = make_booking(regular_user, EventFactory(code="E1"))
    second = make_booking(regular_user, EventFactory(code="E2"))
    make_booking(other_user, EventFactory(code="E3"))
    res = user_client.get(ME)
    assert res.status_code == 200
    assert [b["id"] for b in res.data] == [second.id, first.id]


def test_my_bookings_reports_whether_cancel_is_possible(user_client, regular_user):
    make_booking(regular_user, EventFactory(code="UP"))
    make_booking(regular_user, EventFactory(code="GONE", starts_at=timezone.now() - timedelta(days=1)))
    make_booking(regular_user, EventFactory(code="OLD"), status="cancelled")
    flags = {b["event_code"]: b["can_cancel"] for b in user_client.get(ME).data}
    assert flags == {"UP": True, "GONE": False, "OLD": False}


# ---------- cancellation ----------
def test_cancel_marks_cancelled_and_returns_seats(user_client, regular_user):
    event = EventFactory(seats_available=10)
    booking = make_booking(regular_user, event, tickets=3)
    res = user_client.post(cancel_url(booking))
    assert res.status_code == 200
    booking.refresh_from_db()
    event.refresh_from_db()
    assert booking.status == "cancelled"
    assert event.seats_available == 13


def test_cancel_requires_login(api_client, regular_user):
    booking = make_booking(regular_user, EventFactory())
    assert api_client.post(cancel_url(booking)).status_code == 401


def test_only_owner_can_cancel(other_client, regular_user):
    event = EventFactory(seats_available=10)
    booking = make_booking(regular_user, event)
    assert other_client.post(cancel_url(booking)).status_code == 403
    booking.refresh_from_db()
    event.refresh_from_db()
    assert booking.status == "confirmed"
    assert event.seats_available == 10


def test_cannot_cancel_twice(user_client, regular_user):
    event = EventFactory(seats_available=10)
    booking = make_booking(regular_user, event, tickets=2)
    assert user_client.post(cancel_url(booking)).status_code == 200
    assert user_client.post(cancel_url(booking)).status_code == 400
    event.refresh_from_db()
    assert event.seats_available == 12  # seats returned only once


def test_cannot_cancel_after_event_started(user_client, regular_user):
    event = EventFactory(starts_at=timezone.now() - timedelta(minutes=5), seats_available=10)
    booking = make_booking(regular_user, event)
    assert user_client.post(cancel_url(booking)).status_code == 400
    booking.refresh_from_db()
    assert booking.status == "confirmed"


def test_cancel_unknown_booking_is_404(user_client):
    assert user_client.post("/api/bookings/9999/cancel").status_code == 404