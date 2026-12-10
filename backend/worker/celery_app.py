from celery import Celery
from backend.core.config import get_settings

settings=get_settings()
celery_app=Celery('it_terms_ai',broker=settings.REDIS_URL,backend=settings.REDIS_URL,include=['backend.worker.tasks'])
celery_app.conf.update(task_serializer='json',result_serializer='json',accept_content=['json'],timezone='UTC',enable_utc=True,worker_prefetch_multiplier=1,task_acks_late=True,broker_connection_retry_on_startup=False,broker_transport_options={'socket_connect_timeout':2,'socket_timeout':3,'retry_on_timeout':False}, beat_schedule={'daily-index-rebuild':{'task':'it_terms_ai.rebuild_all','schedule':86400.0}})
