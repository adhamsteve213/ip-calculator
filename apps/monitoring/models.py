from django.conf import settings
from django.db import models


class MonitoredTarget(models.Model):
    TARGET_TYPE_URL = "url"
    TARGET_TYPE_IP = "ip"
    TARGET_TYPE_DOMAIN = "domain"

    TARGET_TYPE_CHOICES = [
        (TARGET_TYPE_URL, "URL"),
        (TARGET_TYPE_IP, "IP Address"),
        (TARGET_TYPE_DOMAIN, "Domain"),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="targets")
    name = models.CharField(max_length=120)
    target = models.CharField(max_length=255)
    target_type = models.CharField(max_length=20, choices=TARGET_TYPE_CHOICES)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.target})"


class MonitoringLog(models.Model):
    target = models.ForeignKey(MonitoredTarget, on_delete=models.CASCADE, related_name="logs")
    is_up = models.BooleanField()
    status_code = models.PositiveIntegerField(null=True, blank=True)
    response_time_ms = models.FloatField(null=True, blank=True)
    alert_message = models.CharField(max_length=255, blank=True)
    checked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-checked_at"]

    def __str__(self):
        return f"{self.target.name} - {'UP' if self.is_up else 'DOWN'}"

