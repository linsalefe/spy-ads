import schedule
import time
import logging
from worker.queues import enqueue_collect_task, enqueue_analyze_task, enqueue_score_task
from app.config import settings

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_collection_pipeline():
    """Executa pipeline completo: coleta -> análise -> score"""
    logger.info("Starting collection pipeline")
    
    # 1. Coletar
    collect_job = enqueue_collect_task()
    logger.info(f"Collect job started: {collect_job}")
    
    # Aguardar um pouco antes de analisar
    time.sleep(10)
    
    # 2. Analisar
    analyze_job = enqueue_analyze_task()
    logger.info(f"Analyze job started: {analyze_job}")
    
    # Aguardar um pouco antes de calcular scores
    time.sleep(5)
    
    # 3. Calcular scores
    score_job = enqueue_score_task()
    logger.info(f"Score job started: {score_job}")
    
    logger.info("Pipeline enqueued successfully")


def start_scheduler():
    """Inicia o scheduler"""
    logger.info("Starting scheduler")
    
    # Agendar coleta a cada X horas
    interval_hours = settings.COLLECTION_INTERVAL_HOURS
    schedule.every(interval_hours).hours.do(run_collection_pipeline)
    
    logger.info(f"Scheduled collection every {interval_hours} hours")
    
    # Loop infinito
    while True:
        schedule.run_pending()
        time.sleep(60)  # Verifica a cada minuto


if __name__ == "__main__":
    start_scheduler()