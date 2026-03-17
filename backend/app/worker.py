import os
from celery import Celery
from app.core.config import settings

celery_app = Celery("fraud_worker")

celery_app.conf.update(
    broker_url=settings.CELERY_BROKER_URL,
    result_backend=settings.CELERY_RESULT_BACKEND,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
)

# Autodiscover tasks
celery_app.autodiscover_tasks(["app.services"])
