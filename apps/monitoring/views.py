from rest_framework import permissions, viewsets

from .models import MonitoredTarget, MonitoringLog
from .serializers import MonitoredTargetSerializer, MonitoringLogSerializer


class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        owner = getattr(obj, "owner", None)
        if owner is None and hasattr(obj, "target"):
            owner = obj.target.owner
        return bool(owner and owner == request.user)


class MonitoredTargetViewSet(viewsets.ModelViewSet):
    serializer_class = MonitoredTargetSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return MonitoredTarget.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class MonitoringLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = MonitoringLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        queryset = MonitoringLog.objects.select_related("target").filter(target__owner=self.request.user)
        target_id = self.request.query_params.get("target_id")
        if target_id:
            queryset = queryset.filter(target_id=target_id)
        return queryset

