from celery import Celery
from config.settings import settings

celery_app = Celery(
    "loyalty_app",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["tasks"]
)

celery_app.conf.update(
    result_expires=3600,
)