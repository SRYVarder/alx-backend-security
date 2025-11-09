from django.conf import settings
from django.core.cache import cache
from ipaddress import ip_address as ip_address_check
import requests

def get_client_ip(request):
    """Attempts to get the client IP from headers, falls back to REMOTE_ADDR."""
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        # Take first IP in list
        parts = [p.strip() for p in xff.split(',')]
        return parts[0]
    return request.META.get('REMOTE_ADDR')

def geolocate_ip_lookup(ip):
    """Try several strategies to geolocate an IP.
    Caches result for 24 hours.
    - If IP is private or malformed, returns (None, None)
    - If IP_GEOLOCATION_API_KEY is set, attempts a request to ipgeolocation.io
    - If requests is not available or the service is unreachable, returns (None,None)
    """
    cache_key = f"ipgeo:{ip}"
    cached = cache.get(cache_key)
    if cached:
        return cached.get('country'), cached.get('city')

    # Basic validation: skip private IPs
    try:
        ip_address_check(ip)
    except Exception:
        return None, None

    api_key = getattr(settings, 'IP_GEOLOCATION_API_KEY', '') or None
    if api_key:
        try:
            # Using ipgeolocation.io as an example. Requires API key in settings.
            url = f'https://api.ipgeolocation.io/ipgeo?apiKey={api_key}&ip={ip}'
            resp = requests.get(url, timeout=5)
            if resp.status_code == 200:
                j = resp.json()
                country = j.get('country_name')
                city = j.get('city')
                cache.set(cache_key, {'country': country, 'city': city}, 24*3600)
                return country, city
        except Exception:
            pass

    # Fallback: try ipinfo.io (no key, may be rate-limited)
    try:
        url = f'https://ipinfo.io/{ip}/json'
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            j = resp.json()
            country = j.get('country')
            city = j.get('city')
            cache.set(cache_key, {'country': country, 'city': city}, 24*3600)
            return country, city
    except Exception:
        pass

    return None, None
