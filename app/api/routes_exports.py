from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.services.exporter import Exporter
import io

router = APIRouter(prefix="/exports", tags=["exports"])


@router.get("/offers/csv")
def export_offers_csv(
    db: Session = Depends(get_db),
    niche: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_days_active: Optional[int] = None
):
    """Exporta ofertas em CSV"""
    exporter = Exporter(db)
    csv_data = exporter.export_offers_csv(
        niche=niche,
        min_price=min_price,
        max_price=max_price,
        min_days_active=min_days_active
    )
    
    output = io.StringIO()
    output.write(csv_data)
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=offers.csv"}
    )


@router.get("/offers/json")
def export_offers_json(
    db: Session = Depends(get_db),
    niche: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_days_active: Optional[int] = None
):
    """Exporta ofertas em JSON"""
    exporter = Exporter(db)
    return exporter.export_offers_json(
        niche=niche,
        min_price=min_price,
        max_price=max_price,
        min_days_active=min_days_active
    )