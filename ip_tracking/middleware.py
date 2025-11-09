from django.utils.deprecation import MiddlewareMixin
from django.http import HttpResponseForbidden
from django.core.cache import cache
from django.conf import settings
from .models import RequestLog, BlockedIP
from .utils import get_client_ip, geolocate_ip_lookup

BLOCKED_CACHE_KEY = 'blocked_ips_cache_v1'

class IPTrackingMiddleware(MiddlewareMixin):
    """Logs each request and blocks IPs present in BlockedIP.
    Uses cache for blocked IP lookups for performance.
    Also enriches logs with geolocation (cached for 24h).
    """

    def _get_blocked_set(self):
        s = cache.get(BLOCKED_CACHE_KEY)
        if s is not None:
            return s
        # load from DB
        ips = set(BlockedIP.objects.values_list('ip_address', flat=True))
        cache.set(BLOCKED_CACHE_KEY, ips, 60)  # small window to allow changes
        return ips

    def process_request(self, request):
        ip = get_client_ip(request) or '0.0.0.0'
        # Check blocked
        blocked = self._get_blocked_set()
        if ip in blocked:
            return HttpResponseForbidden('Forbidden')

        # Log basic request
        path = request.path
        country, city = geolocate_ip_lookup(ip)
        try:
            RequestLog.objects.create(ip_address=ip, path=path, country=country, city=city)
        except Exception:
            # In case DB is not available (e.g., during migrations), fail gracefully
            pass

        # Attach IP to request for downstream usage
        request.client_ip = ip

    def process_response(self, request, response):
        return response
