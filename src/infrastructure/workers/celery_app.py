from celery import Celery

from infrastructure.general import settings

celery_app = Celery(
    "payment",
    broker= settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)