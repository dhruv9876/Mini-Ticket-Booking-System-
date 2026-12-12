from datetime import timedelta

import pytest
from django.utils import timezone

pytestmark = pytest.mark.django_db

URL = "/api/events"


def event_count():
    # Imported lazily so a missing model shows up as a test failure (red),
    # not a collection error.
    from events.models import Event

    return Event.objects.count()


def valid_payload(**overrides):
    payload = {
        "code": "COLD-2027",
        "name": "Coldplay Live",
        "venue": "Wembley Stadium",
        "category": "concert",
        "starts_at": (timezone.now() + timedelta(days=30)).isoformat(),
        "price": "3000.00",
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


def test_anonymous_user_cannot_create_event(api_client):
    res = api_client.post(URL, valid_payload(), format="json")
    assert res.status_code == 401


def test_regular_user_cannot_create_event(user_client):
    res = user_client.post(URL, valid_payload(), format="json")
    assert res.status_code == 403
    assert event_count() == 0


def test_admin_can_create_event(staff_client):
    res = staff_client.post(URL, valid_payload(), format="json")
    assert res.status_code == 201
    assert res.data["code"] == "COLD-2027"
    assert res.data["seats_available"] == 100
    assert event_count() == 1


def test_duplicate_event_code_is_rejected(staff_client):
    staff_client.post(URL, valid_payload(), format="json")
    res = staff_client.post(URL, valid_payload(name="Another"), format="json")
    assert res.status_code == 400
    assert "code" in res.data
    assert event_count() == 1


def test_invalid_category_is_rejected(staff_client):
    res = staff_client.post(URL, valid_payload(category="festival"), format="json")
    assert res.status_code == 400
    assert "category" in res.data


def test_negative_price_is_rejected(staff_client):
    res = staff_client.post(URL, valid_payload(price="-5.00"), format="json")
    assert res.status_code == 400
    assert "price" in res.data


def test_negative_seats_are_rejected(staff_client):
    res = staff_client.post(URL, valid_payload(seats_available=-1), format="json")
    assert res.status_code == 400
    assert "seats_available" in res.data


def test_missing_required_fields_are_rejected(staff_client):
    res = staff_client.post(URL, {"name": "Only a name"}, format="json")
    assert res.status_code == 400
    for field in ("code", "venue", "category", "starts_at", "price", "seats_available"):
        assert field in res.data