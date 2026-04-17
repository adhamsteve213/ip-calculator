from django.urls import path

from .views import DNSLookupAPIView, IPCalculatorAPIView, PingAPIView, PortScanAPIView, TracerouteAPIView

urlpatterns = [
    path("ping", PingAPIView.as_view(), name="ping"),
    path("traceroute", TracerouteAPIView.as_view(), name="traceroute"),
    path("dns-lookup", DNSLookupAPIView.as_view(), name="dns-lookup"),
    path("port-scan", PortScanAPIView.as_view(), name="port-scan"),
    path("ip-calculator", IPCalculatorAPIView.as_view(), name="ip-calculator"),
]

