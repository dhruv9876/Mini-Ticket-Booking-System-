import pytest
from django.contrib.auth import get_user_model

User = get_user_model()
pytestmark = pytest.mark.django_db

REGISTER_URL = "/api/auth/register"
LOGIN_URL = "/api/auth/login"


def test_register_creates_user(api_client):
    res = api_client.post(REGISTER_URL, {
        "username": "alice", "email": "a@x.com", "password": "StrongPass123"
    }, format="json")
    assert res.status_code == 201
    assert User.objects.filter(username="alice").exists()
    assert "password" not in res.data


def test_register_hashes_the_password(api_client):
    api_client.post(REGISTER_URL, {
        "username": "alice", "email": "a@x.com", "password": "StrongPass123"
    }, format="json")
    user = User.objects.get(username="alice")
    assert user.password != "StrongPass123"
    assert user.check_password("StrongPass123")


def test_register_rejects_duplicate_username(api_client):
    User.objects.create_user("alice", "a@x.com", "StrongPass123")
    res = api_client.post(REGISTER_URL, {
        "username": "alice", "email": "b@x.com", "password": "StrongPass123"
    }, format="json")
    assert res.status_code == 400
    assert "username" in res.data


def test_register_rejects_weak_password(api_client):
    res = api_client.post(REGISTER_URL, {
        "username": "alice", "email": "a@x.com", "password": "123"
    }, format="json")
    assert res.status_code == 400
    assert "password" in res.data


def test_register_cannot_create_admin(api_client):
    api_client.post(REGISTER_URL, {
        "username": "mallory", "email": "m@x.com",
        "password": "StrongPass123", "is_staff": True,
    }, format="json")
    assert User.objects.get(username="mallory").is_staff is False


def test_login_returns_jwt_tokens(api_client):
    User.objects.create_user("alice", "a@x.com", "StrongPass123")
    res = api_client.post(LOGIN_URL, {
        "username": "alice", "password": "StrongPass123"
    }, format="json")
    assert res.status_code == 200
    assert "access" in res.data
    assert "refresh" in res.data


def test_login_rejects_wrong_password(api_client):
    User.objects.create_user("alice", "a@x.com", "StrongPass123")
    res = api_client.post(LOGIN_URL, {
        "username": "alice", "password": "wrong"
    }, format="json")
    assert res.status_code == 401


def test_login_response_includes_username_and_role(api_client):
    User.objects.create_user("boss", "b@x.com", "StrongPass123", is_staff=True)
    res = api_client.post(LOGIN_URL, {
        "username": "boss", "password": "StrongPass123"
    }, format="json")
    assert res.data["username"] == "boss"
    assert res.data["is_staff"] is True