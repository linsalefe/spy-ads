from redis import Redis
from rq import Queue
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Conexão Redis
redis_conn = Redis.from_url(settings.REDIS_URL)

# Filas
default_queue = Queue('default', connection=redis_conn)
collect_queue = Queue('collect', connection=redis_conn)
analyze_queue = Queue('analyze', connection=redis_conn)


def enqueue_collect_task(search_terms=None):
    """Enfileira task de coleta"""
    from worker.tasks import collect_ads_task
    
    job = collect_queue.enqueue(
        collect_ads_task,
        search_terms=search_terms,
        job_timeout='30m'
    )
    logger.info(f"Enqueued collect task: {job.id}")
    return job.id


def enqueue_analyze_task():
    """Enfileira task de análise"""
    from worker.tasks import analyze_and_group_task
    
    job = analyze_queue.enqueue(
        analyze_and_group_task,
        job_timeout='10m'
    )
    logger.info(f"Enqueued analyze task: {job.id}")
    return job.id


def enqueue_score_task():
    """Enfileira task de scoring"""
    from worker.tasks import calculate_scores_task
    
    job = default_queue.enqueue(
        calculate_scores_task,
        job_timeout='5m'
    )
    logger.info(f"Enqueued score task: {job.id}")
    return job.id