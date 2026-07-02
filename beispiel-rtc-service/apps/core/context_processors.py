from django.conf import settings


def global_context(request):
    return {
        'SITE_NAME': getattr(settings, 'SITE_NAME', 'RTC-Service'),
        'SITE_URL': getattr(settings, 'SITE_URL', 'https://rtc-service.com'),
        'DEBUG': settings.DEBUG,
        'ADMIN_EMAIL': getattr(settings, 'ADMIN_EMAIL', ''),
    }
