import logging
import socket
import time
from urllib.parse import urlparse

import requests
from celery import shared_task

from .models import MonitoredTarget, MonitoringLog

logger = logging.getLogger(__name__)


def _check_url(target: str, timeout: float = 10.0):
    start = time.perf_counter()
    status_code = None
    is_up = False
    try:
        response = requests.get(target, timeout=timeout)
        status_code = response.status_code
        is_up = 200 <= response.status_code < 500
    except requests.RequestException:
        is_up = False

    response_time = (time.perf_counter() - start) * 1000
    return is_up, status_code, round(response_time, 2)


def _check_ip_or_domain(target: str, timeout: float = 5.0):
    start = time.perf_counter()
    is_up = False

    # Attempt a TCP connection to commonly available ports.
    for port in (80, 443):
        try:
            with socket.create_connection((target, port), timeout=timeout):
                is_up = True
                break
        except OSError:
            continue

    response_time = (time.perf_counter() - start) * 1000
    return is_up, None, round(response_time, 2)


@shared_task
def check_monitored_targets():
    logger.info("Running periodic monitoring check")
    targets = MonitoredTarget.objects.filter(is_active=True)

    for target in targets:
        if target.target_type == MonitoredTarget.TARGET_TYPE_URL:
            parsed = urlparse(target.target)
            normalized_target = target.target if parsed.scheme else f"http://{target.target}"
            is_up, status_code, response_time_ms = _check_url(normalized_target)
        else:
            is_up, status_code, response_time_ms = _check_ip_or_domain(target.target)

        alert_message = ""
        if not is_up:
            alert_message = "Target is down. Email alert integration pending."
            logger.warning("ALERT: %s (%s) is down", target.name, target.target)

        MonitoringLog.objects.create(
            target=target,
            is_up=is_up,
            status_code=status_code,
            response_time_ms=response_time_ms,
            alert_message=alert_message,
        )

    logger.info("Periodic monitoring check finished")

