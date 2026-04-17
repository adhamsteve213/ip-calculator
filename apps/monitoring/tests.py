from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import MonitoredTarget

User = get_user_model()


class MonitoringApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="strongpassword123")
        login_response = self.client.post(
            reverse("login"),
            {"username": "tester", "password": "strongpassword123"},
            format="json",
        )
        token = login_response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_create_target(self):
        response = self.client.post(
            "/api/targets/",
            {
                "name": "Google",
                "target": "https://google.com",
                "target_type": "url",
                "is_active": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(MonitoredTarget.objects.count(), 1)

    def test_create_target_infers_type_from_url_alias(self):
        response = self.client.post(
            "/api/targets/",
            {
                "name": "Example",
                "url": "https://example.com/health",
                "is_active": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["target"], "example.com")
        self.assertEqual(response.data["target_type"], "url")

    def test_create_target_infers_type_from_ip_alias(self):
        response = self.client.post(
            "/api/targets/",
            {
                "name": "Localhost",
                "ip": "127.0.0.1",
                "is_active": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["target"], "127.0.0.1")
        self.assertEqual(response.data["target_type"], "ip")

