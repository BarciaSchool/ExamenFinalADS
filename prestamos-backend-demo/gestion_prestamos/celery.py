import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "gestion_prestamos.settings.dev")
app = Celery("gestion_prestamos")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
