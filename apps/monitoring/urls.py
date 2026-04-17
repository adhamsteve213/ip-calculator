from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MonitoredTargetViewSet, MonitoringLogViewSet

router = DefaultRouter()
router.register(r"targets", MonitoredTargetViewSet, basename="targets")
router.register(r"logs", MonitoringLogViewSet, basename="logs")

urlpatterns = [
    path("", include(router.urls)),
]

