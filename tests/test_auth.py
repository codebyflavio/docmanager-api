import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestRegister:
    def test_register_success(self, api_client):
        url = reverse("auth-register")
        data = {
            "email": "new@example.com",
            "name": "New User",
            "password": "strongpassword123",
            "password_confirm": "strongpassword123",
        }
        response = api_client.post(url, data)
        assert response.status_code == 201
        assert User.objects.filter(email="new@example.com").exists()

    def test_register_password_mismatch(self, api_client):
        url = reverse("auth-register")
        data = {
            "email": "new@example.com",
            "name": "New User",
            "password": "strongpassword123",
            "password_confirm": "differentpassword",
        }
        response = api_client.post(url, data)
        assert response.status_code == 400

    def test_register_duplicate_email(self, api_client, user):
        url = reverse("auth-register")
        data = {
            "email": user.email,
            "name": "Duplicate",
            "password": "strongpassword123",
            "password_confirm": "strongpassword123",
        }
        response = api_client.post(url, data)
        assert response.status_code == 400


@pytest.mark.django_db
class TestLogin:
    def test_login_success(self, api_client, user):
        url = reverse("auth-login")
        response = api_client.post(url, {"email": user.email, "password": "strongpassword123"})
        assert response.status_code == 200
        assert "access" in response.data
        assert "refresh" in response.data
        assert "user" in response.data

    def test_login_wrong_password(self, api_client, user):
        url = reverse("auth-login")
        response = api_client.post(url, {"email": user.email, "password": "wrongpassword"})
        assert response.status_code == 401


@pytest.mark.django_db
class TestMe:
    def test_get_me(self, auth_client, user):
        url = reverse("auth-me")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert response.data["email"] == user.email

    def test_get_me_unauthenticated(self, api_client):
        url = reverse("auth-me")
        response = api_client.get(url)
        assert response.status_code == 401
