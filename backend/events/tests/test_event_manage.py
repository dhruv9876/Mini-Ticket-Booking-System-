from datetime import timedelta

import pytest
from django.utils import timezone

from events.models import Event
from events.tests.factories import EventFactory

pytestmark = pytest.mark.django_db

SEARCH = "/api/events/search"


def detail(event):
    return f"/api/events/{event.id}"


def full_payload(event, **overrides):
    data = {
        "code": event.code, "name": event.name, "venue": event.venue,
        "category": event.category, "starts_at": event.starts_at.isoformat(),
        "price": "500.00", "seats_available": event.seats_available,
    }
    data.update(overrides)
    return data


# ---------- search ----------
def test_search_requires_login(api_client):
    assert api_client.get(SEARCH).status_code == 401


def test_search_by_name_is_case_insensitive(user_client):
    EventFactory(code="A", name="Rock Night")
    EventFactory(code="B", name="Tech Summit")
    res = user_client.get(SEARCH, {"name": "rock"})
    assert [e["code"] for e in res.data] == ["A"]


def test_search_by_venue(user_client):
    EventFactory(code="A", venue="Grand Arena")
    EventFactory(code="B", venue="Small Hall")
    res = user_client.get(SEARCH, {"venue": "arena"})
    assert [e["code"] for e in res.data] == ["A"]


def test_search_by_category(user_client):
    EventFactory(code="A", category="sports")
    EventFactory(code="B", category="theatre")
    res = user_client.get(SEARCH, {"category": "sports"})
    assert [e["code"] for e in res.data] == ["A"]


def test_search_by_price_range(user_client):
    EventFactory(code="CHEAP", price=100)
    EventFactory(code="MID", price=500)
    EventFactory(code="PRICEY", price=2000)
    res = user_client.get(SEARCH, {"min_price": "200", "max_price": "1000"})
    assert [e["code"] for e in res.data] == ["MID"]


def test_search_by_date_range(user_client):
    now = timezone.now()
    EventFactory(code="NEAR", starts_at=now + timedelta(days=2))
    EventFactory(code="FAR", starts_at=now + timedelta(days=40))
    res = user_client.get(SEARCH, {
        "date_from": (now + timedelta(days=30)).date().isoformat(),
        "date_to": (now + timedelta(days=50)).date().isoformat(),
    })
    assert [e["code"] for e in res.data] == ["FAR"]


def test_search_excludes_past_events(user_client):
    EventFactory(code="PAST", starts_at=timezone.now() - timedelta(days=1))
    assert user_client.get(SEARCH).data == []


def test_search_rejects_invalid_category(user_client):
    res = user_client.get(SEARCH, {"category": "festival"})
    assert res.status_code == 400


# ---------- update ----------
def test_admin_can_update_event(staff_client):
    event = EventFactory()
    res = staff_client.put(detail(event), full_payload(event, name="Renamed"), format="json")
    assert res.status_code == 200
    event.refresh_from_db()
    assert event.name == "Renamed"


def test_regular_user_cannot_update_event(user_client):
    event = EventFactory()
    res = user_client.put(detail(event), full_payload(event, name="Hack"), format="json")
    assert res.status_code == 403


def test_update_rejects_duplicate_code(staff_client):
    EventFactory(code="TAKEN")
    event = EventFactory(code="MINE")
    res = staff_client.put(detail(event), full_payload(event, code="TAKEN"), format="json")
    assert res.status_code == 400
    assert "code" in res.data


def test_update_can_keep_own_code(staff_client):
    event = EventFactory(code="MINE")
    res = staff_client.put(detail(event), full_payload(event), format="json")
    assert res.status_code == 200


# ---------- delete ----------
def test_admin_can_delete_event(staff_client):
    event = EventFactory()
    assert staff_client.delete(detail(event)).status_code == 204
    assert not Event.objects.filter(id=event.id).exists()


def test_regular_user_cannot_delete_event(user_client):
    event = EventFactory()
    assert user_client.delete(detail(event)).status_code == 403
    assert Event.objects.filter(id=event.id).exists()


# ---------- add seats ----------
def seats_url(event):
    return f"/api/events/{event.id}/add-seats"


def test_admin_can_add_seats(staff_client):
    event = EventFactory(seats_available=100)
    res = staff_client.post(seats_url(event), {"seats": 50}, format="json")
    assert res.status_code == 200
    event.refresh_from_db()
    assert event.seats_available == 150


def test_regular_user_cannot_add_seats(user_client):
    event = EventFactory(seats_available=100)
    assert user_client.post(seats_url(event), {"seats": 5}, format="json").status_code == 403


@pytest.mark.parametrize("bad", [0, -5, "abc", 2.5, None])
def test_add_seats_rejects_invalid_amounts(staff_client, bad):
    event = EventFactory(seats_available=100)
    res = staff_client.post(seats_url(event), {"seats": bad}, format="json")
    assert res.status_code == 400
    event.refresh_from_db()
    assert event.seats_available == 100


def test_add_seats_unknown_event_is_404(staff_client):
    assert staff_client.post("/api/events/9999/add-seats", {"seats": 5}, format="json").status_code == 404