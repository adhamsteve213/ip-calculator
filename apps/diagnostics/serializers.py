import ipaddress
from urllib.parse import urlsplit

from rest_framework import serializers


def _normalize_host(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        raise serializers.ValidationError("Host is required.")

    # Accept URL, host:port, domain, or IP and normalize to hostname/IP only.
    parsed = urlsplit(raw if "://" in raw else f"//{raw}")
    host = (parsed.hostname or "").strip()
    if not host:
        raise serializers.ValidationError("Invalid host. Provide a valid domain or IP address.")
    return host


class HostSerializer(serializers.Serializer):
    host = serializers.CharField(max_length=255, required=False, allow_blank=True)
    hostname = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    target = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    url = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    domain = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    ip = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)

    def validate(self, attrs):
        raw_host = (
            attrs.get("host")
            or attrs.get("hostname")
            or attrs.get("target")
            or attrs.get("url")
            or attrs.get("domain")
            or attrs.get("ip")
        )
        if not raw_host:
            raise serializers.ValidationError({"host": ["This field is required."]})
        attrs["host"] = _normalize_host(raw_host)
        return attrs


class DNSLookupSerializer(serializers.Serializer):
    host = serializers.CharField(max_length=255, required=False, allow_blank=True)
    hostname = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    target = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    url = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    domain = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    ip = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    record_type = serializers.CharField(max_length=20, default="A")

    def validate(self, attrs):
        raw_host = (
            attrs.get("host")
            or attrs.get("hostname")
            or attrs.get("target")
            or attrs.get("url")
            or attrs.get("domain")
            or attrs.get("ip")
        )
        if not raw_host:
            raise serializers.ValidationError({"host": ["This field is required."]})
        attrs["host"] = _normalize_host(raw_host)
        return attrs

    def validate_record_type(self, value):
        allowed = {"A", "AAAA", "CNAME", "MX", "NS", "TXT", "SOA", "PTR"}
        normalized = (value or "A").strip().upper()
        if normalized not in allowed:
            raise serializers.ValidationError(f"record_type must be one of: {', '.join(sorted(allowed))}")
        return normalized


class PortScanSerializer(serializers.Serializer):
    host = serializers.CharField(max_length=255, required=False, allow_blank=True)
    hostname = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    target = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    url = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    domain = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    ip = serializers.CharField(max_length=255, required=False, allow_blank=True, write_only=True)
    start_port = serializers.IntegerField(min_value=1, max_value=65535, default=1)
    end_port = serializers.IntegerField(min_value=1, max_value=65535, default=256)

    def validate(self, attrs):
        raw_host = (
            attrs.get("host")
            or attrs.get("hostname")
            or attrs.get("target")
            or attrs.get("url")
            or attrs.get("domain")
            or attrs.get("ip")
        )
        if not raw_host:
            raise serializers.ValidationError({"host": ["This field is required."]})
        attrs["host"] = _normalize_host(raw_host)
        if attrs["start_port"] > attrs["end_port"]:
            raise serializers.ValidationError("start_port must be less than or equal to end_port.")
        if attrs["end_port"] - attrs["start_port"] > 2000:
            raise serializers.ValidationError("Port range too large. Maximum range size is 2000.")
        return attrs


class IPCalculatorSerializer(serializers.Serializer):
    cidr = serializers.CharField(max_length=64, required=False, allow_blank=True)
    ip = serializers.CharField(max_length=64, required=False, allow_blank=True)
    prefix = serializers.IntegerField(min_value=0, max_value=128, required=False)

    def validate(self, attrs):
        cidr = (attrs.get("cidr") or "").strip()
        ip = (attrs.get("ip") or "").strip()
        prefix = attrs.get("prefix")

        if cidr and (ip or prefix is not None):
            raise serializers.ValidationError(
                {"cidr": ["Provide either 'cidr' or 'ip' + 'prefix', not both."]}
            )

        if cidr:
            try:
                network = ipaddress.ip_network(cidr, strict=False)
            except ValueError as exc:
                raise serializers.ValidationError({"cidr": [str(exc)]}) from exc
            attrs["network"] = network
            return attrs

        if not ip:
            raise serializers.ValidationError({"cidr": ["This field is required."]})
        if prefix is None:
            raise serializers.ValidationError({"prefix": ["This field is required when using 'ip'."]})

        try:
            ip_obj = ipaddress.ip_address(ip)
        except ValueError as exc:
            raise serializers.ValidationError({"ip": [str(exc)]}) from exc

        max_prefix = 32 if ip_obj.version == 4 else 128
        if prefix > max_prefix:
            raise serializers.ValidationError(
                {"prefix": [f"Prefix out of range for IPv{ip_obj.version}. Maximum is {max_prefix}."]}
            )

        network = ipaddress.ip_network(f"{ip_obj}/{prefix}", strict=False)
        attrs["network"] = network
        return attrs


