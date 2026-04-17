import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

app = Celery("network_monitoring")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "check-monitored-targets-every-30-seconds": {
        "task": "apps.monitoring.tasks.check_monitored_targets",
        "schedule": 30.0,
    },
}

