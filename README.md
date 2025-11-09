# alx-backend-security

Django project implementing an `ip_tracking` app for IP logging, blacklisting, geolocation,
rate limiting, and anomaly detection using Celery.

## Contents
- Django project: `alx_security`
- App: `ip_tracking`
- Middleware: `ip_tracking/middleware.py`
- Models: `RequestLog`, `BlockedIP`, `SuspiciousIP`
- Management command: `block_ip`
- Celery tasks and config
- Sample sensitive view (`/login/`) protected by django-ratelimit

## Requirements
Listed in `requirements.txt`. Install into a virtualenv:
```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Recommended extras:
- Redis for caching & Celery broker (set `REDIS_URL` env var)
- django-ipgeolocation for geolocation lookups (optional)
- django-ratelimit for request rate limiting

## Quick start (local dev)
1. Install dependencies.
2. Configure `.env` or environment variables:
   - `SECRET_KEY` (optional)
   - `REDIS_URL` (optional, default uses local in-memory cache)
   - `IP_GEOLOCATION_API_KEY` (optional, for external geolocation providers)
3. Run migrations:
```
python manage.py migrate
```
4. Create a superuser:
```
python manage.py createsuperuser
```
5. Run the server:
```
python manage.py runserver
```

## Celery
To run Celery worker and beat (if using Celery tasks):
```
celery -A alx_security worker -l info
celery -A alx_security beat -l info
```

## What I implemented
- Middleware logs requests (IP, timestamp, path) to `RequestLog`.
- Blocked IPs are checked in middleware using cache for performance.
- Geolocation is attempted synchronously during logging and cached for 24 hours.
  If `django-ipgeolocation` or an external API key is present, it will be used.
- Management command `block_ip` to add IPs to blacklist.
- Rate-limited login view (`/login/`) using `django-ratelimit`.
- Celery task `detect_anomalies` runs hourly to flag suspicious IPs.

Please review and run the project locally. If you'd like, I can further adapt the code to a specific environment (e.g., Docker, Gunicorn, or a specific Redis host).
