import logging
import random
from .models import PageVisit

logger = logging.getLogger('apps.core')

_CSP = (
    "default-src 'self'; "
    # Spline-3D-Viewer braucht eval/new Function (Szenen-Logik) + WASM-Runtime; Runtime von unpkg
    "script-src 'self' 'unsafe-inline' 'unsafe-eval' 'wasm-unsafe-eval' https://unpkg.com; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; "
    # blob: fuer Spline-Texturen/Worker
    "img-src 'self' data: blob: https://www.openstreetmap.org https://tile.openstreetmap.org; "
    # Spline laedt Szene-/Asset-Dateien von prod.spline.design, Runtime von unpkg
    "connect-src 'self' https://unpkg.com https://prod.spline.design https://*.spline.design; "
    "worker-src 'self' blob:; "
    "frame-ancestors 'none'; "
    "base-uri 'self'; "
    "form-action 'self';"
)

_PAGEVISIT_MAX_DAYS = 90   # Eintraege aelter als 90 Tage werden geloescht
_CLEANUP_CHANCE    = 0.02  # 2% der Requests loesen Bereinigung aus


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault('Content-Security-Policy', _CSP)
        response.setdefault('Permissions-Policy', 'geolocation=(), microphone=(), camera=()')
        return response


_SKIP_PREFIXES = ('/static/', '/media/', '/favicon.ico')


def _anonymize_ip(ip):
    if not ip:
        return None
    if ':' in ip:
        return ip.rsplit(':', 1)[0] + ':0'
    parts = ip.split('.')
    if len(parts) == 4:
        return '.'.join(parts[:3]) + '.0'
    return None


def _cleanup_old_pagevisits():
    from django.utils import timezone
    from datetime import timedelta
    cutoff = timezone.now() - timedelta(days=_PAGEVISIT_MAX_DAYS)
    deleted, _ = PageVisit.objects.filter(timestamp__lt=cutoff).delete()
    if deleted:
        logger.info('PageVisit-Bereinigung: %d Eintraege geloescht (aelter als %d Tage)', deleted, _PAGEVISIT_MAX_DAYS)


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        skip = any(path.startswith(p) for p in _SKIP_PREFIXES)

        if not skip:
            user = getattr(request, 'user', None)
            uid = user.pk if (user and user.is_authenticated) else 'anon'
            logger.debug('%s %s [user=%s]', request.method, path, uid)

        response = self.get_response(request)

        if not skip and request.method == 'GET' and response.status_code == 200:
            try:
                PageVisit.objects.create(
                    path=path[:512],
                    ip_address=_anonymize_ip(request.META.get('REMOTE_ADDR')),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')[:512],
                )
                # Gelegentliche Bereinigung: loescht Eintraege aelter als 90 Tage
                if random.random() < _CLEANUP_CHANCE:
                    _cleanup_old_pagevisits()
            except Exception as e:
                logger.warning('PageVisit konnte nicht gespeichert werden: %s', e)

        return response