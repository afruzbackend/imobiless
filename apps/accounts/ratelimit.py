"""
Simple in-memory rate limiter using Django's cache framework.
Prevents brute-force attacks on login, email code verification, and code resend.
"""
from django.core.cache import cache


def _client_ip(request):
    """Extract client IP, respecting X-Forwarded-For behind a proxy."""
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        return xff.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


def rate_limit_check(request, action, max_attempts, cooldown_seconds):
    """
    Returns (is_allowed: bool, remaining_seconds: int).

    action — unique key like 'login', 'verify', 'resend'
    max_attempts — how many attempts allowed within the window
    cooldown_seconds — window duration in seconds
    """
    ip = _client_ip(request)
    cache_key = f'rl:{action}:{ip}'
    data = cache.get(cache_key)

    if data is None:
        cache.set(cache_key, {'count': 1}, cooldown_seconds)
        return True, 0

    if data['count'] >= max_attempts:
        ttl = cache.ttl(cache_key) if hasattr(cache, 'ttl') else cooldown_seconds
        return False, ttl

    data['count'] += 1
    cache.set(cache_key, data, cooldown_seconds)
    return True, 0


def rate_limit_reset(request, action):
    """Clear rate limit counter (e.g. after successful login)."""
    ip = _client_ip(request)
    cache_key = f'rl:{action}:{ip}'
    cache.delete(cache_key)
