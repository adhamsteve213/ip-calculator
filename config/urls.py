from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

from apps.diagnostics.views import IPCalculatorPageView


def api_root(request):
    return JsonResponse(
        {
            "message": "Network Monitoring & Diagnostics API",
            "endpoints": {
                "auth": "/api/auth/",
                "diagnostics": {
                    "ping": "/api/ping",
                    "traceroute": "/api/traceroute",
                    "dns_lookup": "/api/dns-lookup",
                    "port_scan": "/api/port-scan",
                    "ip_calculator": "/api/ip-calculator",
                },
                "monitoring": {
                    "targets": "/api/targets/",
                    "logs": "/api/logs/",
                },
                "health": "/health/",
                "tools": {
                    "ip_calculator": "/tools/ip-calculator/",
                },
            },
        }
    )


def health_check(request):
    return JsonResponse({"status": "ok"})

urlpatterns = [
    path("", api_root, name="api-root"),
    path("tools/ip-calculator/", IPCalculatorPageView.as_view(), name="ip-calculator-page"),
    path("health/", health_check, name="health-check"),
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/", include("apps.diagnostics.urls")),
    path("api/", include("apps.monitoring.urls")),
]

