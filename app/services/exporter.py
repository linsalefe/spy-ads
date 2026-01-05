import csv
import json
from io import StringIO
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.db.models import Offer, Page, Ad
import logging

logger = logging.getLogger(__name__)


class Exporter:
    """Exportação de dados em CSV e JSON"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def export_offers_csv(
        self,
        niche: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        min_days_active: Optional[int] = None
    ) -> str:
        """Exporta ofertas para CSV"""
        
        query = self.db.query(Offer)
        
        # Aplicar filtros
        if niche:
            query = query.filter(Offer.niche == niche)
        if min_price:
            query = query.filter(Offer.price_min >= min_price)
        if max_price:
            query = query.filter(Offer.price_max <= max_price)
        if min_days_active:
            query = query.filter(Offer.days_active >= min_days_active)
        
        offers = query.order_by(Offer.score.desc()).all()
        
        # Criar CSV
        output = StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            'offer_id', 'page_id', 'page_name', 'niche', 
            'price_min', 'price_max', 'score', 'days_active',
            'variations_count', 'platforms', 'first_seen', 'last_seen'
        ])
        
        # Dados
        for offer in offers:
            writer.writerow([
                offer.offer_id,
                offer.page_id,
                offer.page_name,
                offer.niche,
                offer.price_min,
                offer.price_max,
                offer.score,
                offer.days_active,
                offer.variations_count,
                ','.join(offer.platforms or []),
                offer.first_seen,
                offer.last_seen
            ])
        
        logger.info(f"Exported {len(offers)} offers to CSV")
        return output.getvalue()
    
    def export_offers_json(
        self,
        niche: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        min_days_active: Optional[int] = None
    ) -> List[Dict]:
        """Exporta ofertas para JSON"""
        
        query = self.db.query(Offer)
        
        # Aplicar filtros
        if niche:
            query = query.filter(Offer.niche == niche)
        if min_price:
            query = query.filter(Offer.price_min >= min_price)
        if max_price:
            query = query.filter(Offer.price_max <= max_price)
        if min_days_active:
            query = query.filter(Offer.days_active >= min_days_active)
        
        offers = query.order_by(Offer.score.desc()).all()
        
        result = []
        for offer in offers:
            result.append({
                'offer_id': offer.offer_id,
                'page_id': offer.page_id,
                'page_name': offer.page_name,
                'niche': offer.niche,
                'price_min': offer.price_min,
                'price_max': offer.price_max,
                'score': offer.score,
                'days_active': offer.days_active,
                'variations_count': offer.variations_count,
                'platforms': offer.platforms,
                'first_seen': offer.first_seen.isoformat() if offer.first_seen else None,
                'last_seen': offer.last_seen.isoformat() if offer.last_seen else None,
                'canonical_text': offer.canonical_text
            })
        
        logger.info(f"Exported {len(offers)} offers to JSON")
        return result