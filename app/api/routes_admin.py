from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional
from worker.tasks import collect_ads_task, analyze_and_group_task, calculate_scores_task
import logging

router = APIRouter(prefix="/admin", tags=["admin"])
logger = logging.getLogger(__name__)


class CollectRequest(BaseModel):
    search_terms: Optional[List[str]] = None


@router.post("/collect")
def trigger_collection(
    request: CollectRequest,
    background_tasks: BackgroundTasks
):
    """
    Dispara coleta manual de anúncios
    """
    
    search_terms = request.search_terms
    
    if not search_terms:
        search_terms = [
            "emagrecer",
            "perder peso",
            "ganhar dinheiro",
            "curso online",
            "bíblia",
            "atividades professores"
        ]
    
    background_tasks.add_task(run_full_pipeline, search_terms)
    
    return {
        "status": "started",
        "message": f"Coleta iniciada para {len(search_terms)} termos",
        "terms": search_terms
    }


@router.post("/analyze")
def trigger_analysis(background_tasks: BackgroundTasks):
    """Dispara análise e cálculo de scores dos dados já coletados"""
    
    background_tasks.add_task(run_analysis_pipeline)
    
    return {
        "status": "started",
        "message": "Análise e cálculo de scores iniciados"
    }


def run_full_pipeline(search_terms: List[str]):
    """Pipeline completo: coleta -> análise -> score"""
    try:
        logger.info("Starting full pipeline")
        
        total = collect_ads_task(search_terms)
        logger.info(f"Collected {total} new ads")
        
        analyze_and_group_task()
        logger.info("Analysis completed")
        
        calculate_scores_task()
        logger.info("Scores calculated")
        
        logger.info("Full pipeline completed successfully")
        
    except Exception as e:
        logger.error(f"Error in pipeline: {e}")


def run_analysis_pipeline():
    """Pipeline de análise: análise -> score"""
    try:
        logger.info("Starting analysis pipeline")
        
        analyze_and_group_task()
        logger.info("Analysis completed")
        
        calculate_scores_task()
        logger.info("Scores calculated")
        
        logger.info("Analysis pipeline completed successfully")
        
    except Exception as e:
        logger.error(f"Error in analysis pipeline: {e}")