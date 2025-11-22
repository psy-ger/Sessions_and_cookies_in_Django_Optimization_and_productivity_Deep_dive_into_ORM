from .celery import app as celery_app

# expose celery app
__all__ = ('celery_app',)
