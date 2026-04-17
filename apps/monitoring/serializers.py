import ipaddress
from urllib.parse import urlsplit

from rest_framework import serializers

from .models import MonitoredTarget, MonitoringLog


class MonitoredTargetSerializer(serializers.ModelSerializer):
    target = serializers.CharField(required=False, allow_blank=True)
    target_type = serializers.ChoiceField(
        choices=MonitoredTarget.TARGET_TYPE_CHOICES,
        required=False,
    )
    url = serializers.CharField(required=False, allow_blank=True, write_only=True)
    host = serializers.CharField(required=False, allow_blank=True, write_only=True)
    domain = serializers.CharField(required=False, allow_blank=True, write_only=True)
    ip = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = MonitoredTarget
        fields = (
            "id",
            "name",
            "target",
            "target_type",
            "url",
            "host",
            "domain",
            "ip",
            "is_active",
            "created_at",
        )
        read_only_fields = ("id", "created_at")

    @staticmethod
    def _normalize_target(raw: str) -> str:
        value = (raw or "").strip()
        if not value:
            return ""
        parsed = urlsplit(value if "://" in value else f"//{value}")
        return (parsed.hostname or value).strip()

    @staticmethod
    def _infer_target_type(target: str) -> str:
        try:
            ipaddress.ip_address(target)
            return MonitoredTarget.TARGET_TYPE_IP
        except ValueError:
            pass

        # A scheme implies URL; otherwise treat as domain.
        if "://" in target:
            return MonitoredTarget.TARGET_TYPE_URL
        return MonitoredTarget.TARGET_TYPE_DOMAIN

    def validate(self, attrs):
        raw_target = (
            attrs.get("target")
            or attrs.get("url")
            or attrs.get("host")
            or attrs.get("domain")
            or attrs.get("ip")
        )
        if not raw_target:
            raise serializers.ValidationError({"target": ["This field is required."]})

        attrs["target"] = self._normalize_target(raw_target)
        if not attrs["target"]:
            raise serializers.ValidationError({"target": ["Provide a valid domain, URL, or IP address."]})

        if not attrs.get("target_type"):
            attrs["target_type"] = self._infer_target_type(raw_target)

        for alias in ("url", "host", "domain", "ip"):
            attrs.pop(alias, None)
        return attrs


class MonitoringLogSerializer(serializers.ModelSerializer):
    target_name = serializers.CharField(source="target.name", read_only=True)

    class Meta:
        model = MonitoringLog
        fields = (
            "id",
            "target",
            "target_name",
            "is_up",
            "status_code",
            "response_time_ms",
            "alert_message",
            "checked_at",
        )

