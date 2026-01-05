import re
import unicodedata
from typing import Optional


def normalize_text(text: str) -> str:
    """Normaliza texto removendo acentos e caracteres especiais"""
    if not text:
        return ""
    
    # Remove acentos
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ascii', 'ignore').decode('utf-8')
    
    # Lowercase e trim
    text = text.lower().strip()
    
    # Remove múltiplos espaços
    text = re.sub(r'\s+', ' ', text)
    
    return text


def extract_domain(url: str) -> Optional[str]:
    """Extrai domínio de uma URL"""
    if not url:
        return None
    
    pattern = r'https?://(?:www\.)?([^/]+)'
    match = re.search(pattern, url)
    
    if match:
        return match.group(1)
    
    return None


def truncate_text(text: str, max_length: int = 100) -> str:
    """Trunca texto com reticências"""
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length] + "..."


def clean_price_text(text: str) -> str:
    """Limpa texto de preço"""
    if not text:
        return ""
    
    # Remove tudo exceto números, vírgula e ponto
    return re.sub(r'[^\d,.]', '', text)