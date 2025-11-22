import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE',
                      'sessions_and_cookies.settings')
app = Celery('sessions_and_cookies')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
