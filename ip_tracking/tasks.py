from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count
from .models import RequestLog, SuspiciousIP

@shared_task
def detect_anomalies():
    """
    Hourly anomaly detection:
    - Flags IPs making >100 requests/hour
    - Flags IPs accessing /admin or /login
    Stores results in SuspiciousIP model.
    """
    now = timezone.now()
    one_hour_ago = now - timedelta(hours=1)

    # High-frequency requests
    frequent_ips = (
        RequestLog.objects
        .filter(timestamp__gte=one_hour_ago)
        .values('ip_address')
        .annotate(total=Count('id'))
        .filter(total__gt=100)
    )

    for entry in frequent_ips:
        ip = entry['ip_address']
        SuspiciousIP.objects.get_or_create(
            ip_address=ip,
            reason=f"high_requests:{entry['total']}"
        )

    # Sensitive endpoints access
    sensitive_paths = ['/admin', '/login']
    sensitive_ips = (
        RequestLog.objects
        .filter(timestamp__gte=one_hour_ago, path__in=sensitive_paths)
        .values('ip_address')
        .distinct()
    )

    for entry in sensitive_ips:
        ip = entry['ip_address']
        SuspiciousIP.objects.get_or_create(
            ip_address=ip,
            reason="accessed_sensitive_path"
        )

    return "Anomaly detection completed successfully"
