import logging
import subprocess

from django.conf import settings
from django.views.generic import TemplateView
from dns.exception import DNSException
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import DNSLookupSerializer, HostSerializer, IPCalculatorSerializer, PortScanSerializer
from .services import calculate_ip_network_details, run_dns_lookup, run_ping, run_port_scan, run_traceroute

logger = logging.getLogger(__name__)

DIAGNOSTICS_PERMISSION_CLASSES = (
    [permissions.AllowAny] if settings.ALLOW_ANONYMOUS_DIAGNOSTICS else [permissions.IsAuthenticated]
)
DIAGNOSTICS_AUTHENTICATION_CLASSES = [] if settings.ALLOW_ANONYMOUS_DIAGNOSTICS else None


class PingAPIView(APIView):
    permission_classes = DIAGNOSTICS_PERMISSION_CLASSES
    if DIAGNOSTICS_AUTHENTICATION_CLASSES is not None:
        authentication_classes = DIAGNOSTICS_AUTHENTICATION_CLASSES

    def post(self, request):
        serializer = HostSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            result = run_ping(serializer.validated_data["host"])
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except subprocess.TimeoutExpired:
            return Response({"error": "Ping request timed out."}, status=status.HTTP_408_REQUEST_TIMEOUT)
        except FileNotFoundError:
            return Response(
                {"error": "Ping command is not available on this server."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except Exception:
            logger.exception("Unexpected error while handling ping request")
            return Response(
                {"error": "Unexpected server error while running ping."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        return Response(result, status=status.HTTP_200_OK)


class TracerouteAPIView(APIView):
    permission_classes = DIAGNOSTICS_PERMISSION_CLASSES
    if DIAGNOSTICS_AUTHENTICATION_CLASSES is not None:
        authentication_classes = DIAGNOSTICS_AUTHENTICATION_CLASSES

    def post(self, request):
        serializer = HostSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            result = run_traceroute(serializer.validated_data["host"])
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except subprocess.TimeoutExpired:
            return Response({"error": "Traceroute request timed out."}, status=status.HTTP_408_REQUEST_TIMEOUT)
        except FileNotFoundError:
            return Response(
                {"error": "Traceroute command is not available on this server."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except Exception:
            logger.exception("Unexpected error while handling traceroute request")
            return Response(
                {"error": "Unexpected server error while running traceroute."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        return Response(result, status=status.HTTP_200_OK)


class DNSLookupAPIView(APIView):
    permission_classes = DIAGNOSTICS_PERMISSION_CLASSES
    if DIAGNOSTICS_AUTHENTICATION_CLASSES is not None:
        authentication_classes = DIAGNOSTICS_AUTHENTICATION_CLASSES

    def post(self, request):
        serializer = DNSLookupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        host = serializer.validated_data["host"]
        record_type = serializer.validated_data["record_type"]

        try:
            records = run_dns_lookup(host, record_type)
        except (DNSException, ValueError) as exc:
            return Response(
                {"error": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception:
            logger.exception("Unexpected error while handling dns lookup request")
            return Response(
                {"error": "Unexpected server error while running DNS lookup."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {
                "host": host,
                "record_type": record_type,
                "records": records,
            },
            status=status.HTTP_200_OK,
        )


class PortScanAPIView(APIView):
    permission_classes = DIAGNOSTICS_PERMISSION_CLASSES
    if DIAGNOSTICS_AUTHENTICATION_CLASSES is not None:
        authentication_classes = DIAGNOSTICS_AUTHENTICATION_CLASSES

    def post(self, request):
        serializer = PortScanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        try:
            ports = run_port_scan(payload["host"], payload["start_port"], payload["end_port"])
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception:
            logger.exception("Unexpected error while handling port scan request")
            return Response(
                {"error": "Unexpected server error while running port scan."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        return Response(
            {
                "host": payload["host"],
                "range": [payload["start_port"], payload["end_port"]],
                "open_ports": ports,
            },
            status=status.HTTP_200_OK,
        )


class IPCalculatorAPIView(APIView):
    permission_classes = DIAGNOSTICS_PERMISSION_CLASSES
    if DIAGNOSTICS_AUTHENTICATION_CLASSES is not None:
        authentication_classes = DIAGNOSTICS_AUTHENTICATION_CLASSES

    def post(self, request):
        serializer = IPCalculatorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        network = serializer.validated_data["network"]
        return Response(calculate_ip_network_details(network), status=status.HTTP_200_OK)


class IPCalculatorPageView(TemplateView):
    template_name = "ip_calculator.html"


