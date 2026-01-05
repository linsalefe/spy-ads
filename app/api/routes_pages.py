from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.db.models import Page, Ad

router = APIRouter(prefix="/pages", tags=["pages"])


@router.get("/")
def list_pages(
    db: Session = Depends(get_db),
    min_active_ads: Optional[int] = None,
    limit: int = Query(50, le=200),
    offset: int = 0
):
    """Lista páginas anunciantes ordenadas por score"""
    query = db.query(Page)
    
    if min_active_ads:
        query = query.filter(Page.active_ads_count >= min_active_ads)
    
    query = query.order_by(Page.score.desc())
    total = query.count()
    pages = query.limit(limit).offset(offset).all()
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "data": pages
    }


@router.get("/{page_id}")
def get_page_detail(page_id: str, db: Session = Depends(get_db)):
    """Detalhe de uma página com seus anúncios"""
    page = db.query(Page).filter(Page.page_id == page_id).first()
    
    if not page:
        return {"error": "Page not found"}, 404
    
    ads = db.query(Ad).filter(Ad.page_id == page_id).all()
    
    return {
        "page": page,
        "ads_count": len(ads),
        "ads": ads
    }