from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import RequestFactory
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from config.middleware import ApiExceptionMiddleware

User = get_user_model()


class DiagnosticsApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="diagtester", password="strongpassword123")
        login_response = self.client.post(
            reverse("login"),
            {"username": "diagtester", "password": "strongpassword123"},
            format="json",
        )
        token = login_response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_ping_requires_host(self):
        response = self.client.post("/api/ping", {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("host", response.data)

    @patch("apps.diagnostics.views.run_ping")
    def test_ping_accepts_url_and_normalizes_host(self, mock_run_ping):
        mock_run_ping.return_value = {
            "command": "ping -n 4 google.com",
            "return_code": 0,
            "stdout": "",
            "stderr": "",
        }

        response = self.client.post(
            "/api/ping",
            {"host": "https://google.com/search?q=test"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_run_ping.assert_called_once_with("google.com")

    @patch("apps.diagnostics.views.run_dns_lookup")
    def test_dns_lookup_accepts_target_alias(self, mock_run_dns_lookup):
        mock_run_dns_lookup.return_value = ["142.250.183.14"]

        response = self.client.post(
            "/api/dns-lookup",
            {"target": "https://google.com", "record_type": "A"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_run_dns_lookup.assert_called_once_with("google.com", "A")

    @patch("apps.diagnostics.views.run_dns_lookup")
    def test_dns_lookup_accepts_hostname_alias(self, mock_run_dns_lookup):
        mock_run_dns_lookup.return_value = ["8.8.8.8"]

        response = self.client.post(
            "/api/dns-lookup",
            {"hostname": "8.8.8.8", "record_type": "A"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_run_dns_lookup.assert_called_once_with("8.8.8.8", "A")

    @patch("apps.diagnostics.views.run_dns_lookup")
    def test_dns_lookup_ignores_invalid_token_in_anonymous_mode(self, mock_run_dns_lookup):
        mock_run_dns_lookup.return_value = ["8.8.8.8"]
        self.client.credentials(HTTP_AUTHORIZATION="Bearer invalid.token.value")

        response = self.client.post(
            "/api/dns-lookup",
            {"host": "8.8.8.8", "record_type": "A"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        mock_run_dns_lookup.assert_called_once_with("8.8.8.8", "A")

    @patch("apps.diagnostics.views.run_port_scan")
    def test_port_scan_returns_400_for_unresolvable_host(self, mock_run_port_scan):
        mock_run_port_scan.side_effect = ValueError("Unable to resolve host 'bad-host'.")

        response = self.client.post(
            "/api/port-scan",
            {"host": "bad-host", "start_port": 80, "end_port": 82},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"], "Unable to resolve host 'bad-host'.")

    @patch("apps.diagnostics.views.run_port_scan")
    def test_port_scan_unexpected_error_returns_json_500(self, mock_run_port_scan):
        mock_run_port_scan.side_effect = RuntimeError("boom")

        response = self.client.post(
            "/api/port-scan",
            {"host": "google.com", "start_port": 80, "end_port": 82},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(response.data["error"], "Unexpected server error while running port scan.")

    def test_ip_calculator_with_cidr_returns_network_details(self):
        response = self.client.post(
            "/api/ip-calculator",
            {"cidr": "192.168.10.24/27"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["network_address"], "192.168.10.0")
        self.assertEqual(response.data["prefix_length"], 27)
        self.assertEqual(response.data["total_addresses"], 32)

    def test_ip_calculator_rejects_ambiguous_payload(self):
        response = self.client.post(
            "/api/ip-calculator",
            {"cidr": "10.0.0.0/24", "ip": "10.0.0.10", "prefix": 24},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cidr", response.data)

    def test_ip_calculator_page_route_is_available(self):
        response = self.client.get("/tools/ip-calculator/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertContains(response, "IP/Subnet Calculator")

    def test_api_exception_middleware_returns_json_payload(self):
        factory = RequestFactory()
        request = factory.get("/api/fail")

        def boom(_request):
            raise RuntimeError("unexpected")

        middleware = ApiExceptionMiddleware(boom)
        response = middleware(request)

        self.assertEqual(response.status_code, 500)
        self.assertJSONEqual(
            response.content.decode("utf-8"),
            {"error": "Unexpected server error.", "status_code": 500},
        )

