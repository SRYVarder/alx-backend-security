from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.conf import settings
from ratelimit.decorators import ratelimit

# django-ratelimit decorator
try:
    from ratelimit.decorators import ratelimit
except Exception:
    def ratelimit(**kwargs):
        def _dec(fn):
            return fn
        return _dec

@require_http_methods(['GET', 'POST'])
def login_view(request):
    """Rate-limited login view (different limits for auth vs anonymous)."""
    if request.user.is_authenticated:
        rate = settings.RATE_LIMITS.get('authenticated', '10/m')
    else:
        rate = settings.RATE_LIMITS.get('anonymous', '5/m')

    @ratelimit(key='ip', rate=rate, block=True)
    def inner(request):
        if request.method == 'POST':
            return JsonResponse({
                'detail': 'login attempted',
                'ip': getattr(request, 'client_ip', None)
            })
        return JsonResponse({'detail': 'login page'})

    return inner(request)
    
def ip_status(request):
    ip = getattr(request, 'client_ip', None)
    return JsonResponse({'ip': ip or request.META.get('REMOTE_ADDR')})
