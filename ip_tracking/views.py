from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.conf import settings

# django-ratelimit decorator
try:
    from ratelimit.decorators import ratelimit
except Exception:
    def ratelimit(**kwargs):
        def _dec(fn):
            return fn
        return _dec

@require_http_methods(['GET', 'POST'])
@ratelimit(key='ip', rate='5/m', method=['POST'], block=True)
def login_view(request):
    """A dummy login view to demonstrate rate limiting.
    - Anonymous users: 5 requests/minute (configured here)
    - If django-ratelimit is installed, block True will return 429 for exceeded limit.
    """
    if request.method == 'POST':
        # Dummy behavior; in real app validate credentials
        return JsonResponse({'detail': 'login attempted', 'ip': getattr(request, 'client_ip', None)})
    return JsonResponse({'detail': 'login page', 'ip': getattr(request, 'client_ip', None)})

def ip_status(request):
    ip = getattr(request, 'client_ip', None)
    return JsonResponse({'ip': ip or request.META.get('REMOTE_ADDR')})
