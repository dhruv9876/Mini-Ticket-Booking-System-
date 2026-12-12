from datetime import timedelta

import pytest
from django.utils import timezone

from events.tests.factories import EventFactory

pytestmark = pytest.mark.django_db

URL = "/api/events"


def test_anonymous_user_cannot_list_events(api_client):
    assert api_client.get(URL).status_code == 401


def test_regular_user_can_list_events(user_client):
    EventFactory(code="A-1")
    res = user_client.get(URL)
    assert res.status_code == 200
    assert [e["code"] for e in res.data] == ["A-1"]


def test_list_excludes_past_events(user_client):
    EventFactory(code="FUTURE")
    EventFactory(code="PAST", starts_at=timezone.now() - timedelta(days=1))
    assert [e["code"] for e in user_client.get(URL).data] == ["FUTURE"]


def test_list_is_ordered_by_soonest_first(user_client):
    now = timezone.now()
    EventFactory(code="LATER", starts_at=now + timedelta(days=10))
    EventFactory(code="SOON", starts_at=now + timedelta(days=1))
    assert [e["code"] for e in user_client.get(URL).data] == ["SOON", "LATER"]


def test_list_includes_sold_out_events(user_client):
    EventFactory(code="FULL", seats_available=0)
    assert [e["code"] for e in user_client.get(URL).data] == ["FULL"]