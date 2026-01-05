from datetime import datetime, timedelta
from typing import Optional


def parse_iso_datetime(date_string: str) -> Optional[datetime]:
    """Parse ISO datetime string"""
    if not date_string:
        return None
    
    try:
        return datetime.fromisoformat(date_string.replace('Z', '+00:00'))
    except (ValueError, AttributeError):
        return None


def calculate_days_between(start: datetime, end: datetime) -> int:
    """Calcula dias entre duas datas"""
    if not start or not end:
        return 0
    
    delta = end - start
    return delta.days


def get_date_range(days: int = 30) -> tuple:
    """Retorna range de datas (início, fim)"""
    end = datetime.utcnow()
    start = end - timedelta(days=days)
    
    return start, end


def format_datetime_br(dt: datetime) -> str:
    """Formata datetime para padrão brasileiro"""
    if not dt:
        return ""
    
    return dt.strftime("%d/%m/%Y %H:%M")


def is_active(start_time: Optional[datetime], stop_time: Optional[datetime]) -> bool:
    """Verifica se anúncio está ativo"""
    now = datetime.utcnow()
    
    if not start_time:
        return False
    
    # Se não tem stop_time, está ativo
    if not stop_time:
        return start_time <= now
    
    # Se tem stop_time, verifica se está no range
    return start_time <= now <= stop_time