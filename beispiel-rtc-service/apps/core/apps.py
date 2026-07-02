import sys
from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.core'
    verbose_name = 'Core'

    def ready(self):
        # Only start the reminder thread in web-server mode.
        # Management commands (migrate, collectstatic, etc.) must not spawn it.
        argv = sys.argv
        if argv and 'manage.py' in argv[0]:
            cmd = argv[1] if len(argv) > 1 else ''
            if cmd not in ('runserver', 'runserver_plus', ''):
                return

        import threading
        import time
        import logging

        log = logging.getLogger('apps.core')

        def _reminder_loop():
            time.sleep(30)          # Let Django fully initialize first
            while True:
                try:
                    from apps.core.views import send_due_reminders
                    send_due_reminders()
                except Exception as exc:
                    log.error(f'Reminder-Scheduler Fehler: {exc}')
                time.sleep(3600)    # Check every hour

        # NOTE: With multiple Gunicorn workers this thread starts once per worker.
        # That is intentional and harmless: send_due_reminders() claims each
        # PreisAngebot atomically via filter().update() before sending, so no
        # duplicate e-mails are ever dispatched regardless of worker count.
        t = threading.Thread(target=_reminder_loop, daemon=True, name='rechner-reminders')
        t.start()
        log.info('Reminder-Scheduler gestartet (stündlicher Check)')
