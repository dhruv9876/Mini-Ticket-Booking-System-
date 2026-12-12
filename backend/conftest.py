import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    """An unauthenticated API client."""
    return APIClient()


@pytest.fixture
def regular_user(db):
    return User.objects.create_user("alice", "alice@x.com", "StrongPass123")


@pytest.fixture
def staff_user(db):
    """An admin, i.e. a user with is_staff=True."""
    return User.objects.create_user(
        "boss", "boss@x.com", "StrongPass123", is_staff=True
    )


@pytest.fixture
def user_client(regular_user):
    """API client authenticated as a regular user."""
    client = APIClient()
    client.force_authenticate(regular_user)
    return client


@pytest.fixture
def staff_client(staff_user):
    """API client authenticated as an admin."""
    client = APIClient()
    client.force_authenticate(staff_user)
    return client