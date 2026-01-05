import requests
import time
from typing import List, Dict, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MetaAdLibraryClient:
    """Cliente para Meta Ad Library API"""
    
    BASE_URL = "https://graph.facebook.com/v18.0/ads_archive"
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.session = requests.Session()
    
    def search_ads(
        self,
        search_terms: str,
        ad_reached_countries: str = "BR",
        ad_active_status: str = "ACTIVE",
        limit: int = 100,
        max_pages: Optional[int] = None
    ) -> List[Dict]:
        """
        Busca anúncios na Ad Library
        
        Args:
            search_terms: Termos de busca
            ad_reached_countries: País (BR)
            ad_active_status: Status (ACTIVE, INACTIVE, ALL)
            limit: Resultados por página
            max_pages: Máximo de páginas (None = todas)
        
        Returns:
            Lista de anúncios
        """
        all_ads = []
        params = {
            "access_token": self.access_token,
            "search_terms": search_terms,
            "ad_reached_countries": ad_reached_countries,
            "ad_active_status": ad_active_status,
            "limit": limit,
            "fields": "id,ad_creation_time,ad_creative_bodies,ad_creative_link_titles,ad_delivery_start_time,ad_delivery_stop_time,ad_snapshot_url,page_id,page_name,publisher_platforms"
        }
        
        page_count = 0
        
        while True:
            try:
                response = self.session.get(self.BASE_URL, params=params, timeout=30)
                
                # Rate limit handling
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", 60))
                    logger.warning(f"Rate limit hit. Waiting {retry_after}s")
                    time.sleep(retry_after)
                    continue
                
                response.raise_for_status()
                data = response.json()
                
                ads = data.get("data", [])
                if not ads:
                    break
                
                all_ads.extend(ads)
                page_count += 1
                
                logger.info(f"Fetched page {page_count}: {len(ads)} ads")
                
                # Verificar se há próxima página
                paging = data.get("paging", {})
                next_url = paging.get("next")
                
                if not next_url:
                    break
                
                if max_pages and page_count >= max_pages:
                    break
                
                # Preparar próxima requisição
                params = {"access_token": self.access_token}
                response = self.session.get(next_url, timeout=30)
                
                time.sleep(1)  # Rate limit friendly
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching ads: {e}")
                break
        
        logger.info(f"Total ads fetched: {len(all_ads)}")
        return all_ads