from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.db.models import Offer, Ad
from app.services.scoring import ScoringEngine

router = APIRouter(prefix="/offers", tags=["offers"])


@router.get("/")
def list_offers(
    db: Session = Depends(get_db),
    niche: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_days_active: Optional[int] = None,
    platform: Optional[str] = None,
    limit: int = Query(50, le=200),
    offset: int = 0
):
    """Lista ofertas com filtros e ordenação por score"""
    query = db.query(Offer)
    
    if niche:
        query = query.filter(Offer.niche == niche)
    if min_price:
        query = query.filter(Offer.price_min >= min_price)
    if max_price:
        query = query.filter(Offer.price_max <= max_price)
    if min_days_active:
        query = query.filter(Offer.days_active >= min_days_active)
    
    query = query.order_by(Offer.score.desc())
    total = query.count()
    offers = query.limit(limit).offset(offset).all()
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "data": offers
    }


@router.get("/{offer_id}")
def get_offer_detail(offer_id: int, db: Session = Depends(get_db)):
    """Detalhe completo de uma oferta com suas variações"""
    offer = db.query(Offer).filter(Offer.offer_id == offer_id).first()
    
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    # Buscar ads relacionados
    ads = offer.ads
    
    return {
        "offer": offer,
        "variations": len(ads),
        "ads": ads,
        "score_explanation": {
            "days_active": offer.days_active,
            "variations_count": len(ads),
            "platforms": offer.platforms,
            "score": offer.score
        }
    }