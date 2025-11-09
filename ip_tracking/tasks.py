from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count
from .models import RequestLog, SuspiciousIP, BlockedIP
from django.core.cache import cache
from ip_tracking.middleware import BLOCKED_CACHE_KEY

@shared_task
def detect_anomalies():
    """Hourly task to detect IPs making >100 requests in the past hour
    or accessing sensitive paths, and flag them as suspicious.
    """
    now = timezone.now()
    since = now - timedelta(hours=1)
    qs = RequestLog.objects.filter(timestamp__gte=since)
    # IPs with counts
    counts = qs.values('ip_address').annotate(cnt=Count('id')).order_by('-cnt')[:200]
    flagged = []
    for row in counts:
        ip = row['ip_address']
        cnt = row['cnt']
        if cnt > 100:
            SuspiciousIP.objects.create(ip_address=ip, reason=f'high_requests:{cnt}')
            flagged.append(ip)
    # Sensitive paths
    sensitive = qs.filter(path__in=['/admin/', '/login/']).values('ip_address').distinct()
    for row in sensitive:
        ip = row['ip_address']
        SuspiciousIP.objects.get_or_create(ip_address=ip, reason='accessed_sensitive_path')
        flagged.append(ip)
    # Optionally, auto-block egregious offenders (example: >1000 requests)
    for r in counts:
        if r['cnt'] > 1000:
            ip = r['ip_address']
            BlockedIP.objects.get_or_create(ip_address=ip)
            cache.delete(BLOCKED_CACHE_KEY)
    return {'flagged': flagged}
