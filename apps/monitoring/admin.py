from django.contrib import admin

from .models import MonitoredTarget, MonitoringLog


@admin.register(MonitoredTarget)
class MonitoredTargetAdmin(admin.ModelAdmin):
    list_display = ("name", "target", "target_type", "owner", "is_active", "created_at")
    search_fields = ("name", "target", "owner__username")
    list_filter = ("target_type", "is_active")


@admin.register(MonitoringLog)
class MonitoringLogAdmin(admin.ModelAdmin):
    list_display = ("target", "is_up", "status_code", "response_time_ms", "checked_at")
    search_fields = ("target__name", "target__target")
    list_filter = ("is_up",)

