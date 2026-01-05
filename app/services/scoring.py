from typing import Dict, List
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class ScoringEngine:
    """Calcula score de escala para ofertas e páginas"""
    
    # Pesos para o score
    WEIGHT_LONGEVITY = 0.35  # Dias ativos
    WEIGHT_VOLUME = 0.25     # Quantidade de ads
    WEIGHT_VARIATIONS = 0.20 # Variações de copy
    WEIGHT_PLATFORMS = 0.15  # FB + IG
    WEIGHT_RECURRENCE = 0.05 # Reaparições
    
    def calculate_offer_score(self, offer_data: Dict) -> float:
        """
        Calcula score de uma oferta
        
        Args:
            offer_data: {
                'ads': List[Dict],  # Lista de ads da oferta
                'first_seen': datetime,
                'last_seen': datetime
            }
        
        Returns:
            Score de 0 a 100
        """
        ads = offer_data.get('ads', [])
        if not ads:
            return 0.0
        
        # 1. Longevidade (quantos dias está ativo)
        first_seen = offer_data.get('first_seen')
        last_seen = offer_data.get('last_seen')
        
        if first_seen and last_seen:
            days_active = (last_seen - first_seen).days
        else:
            days_active = 1
        
        # Normalizar: 30+ dias = score máximo
        longevity_score = min(days_active / 30.0, 1.0) * 100
        
        # 2. Volume (quantidade de ads ativos)
        volume_score = min(len(ads) / 20.0, 1.0) * 100
        
        # 3. Variações (diferentes copies/títulos)
        unique_hashes = len(set(ad.get('hash', '') for ad in ads))
        variations_score = min(unique_hashes / 10.0, 1.0) * 100
        
        # 4. Multiplataforma (FB + IG)
        all_platforms = set()
        for ad in ads:
            platforms = ad.get('platforms', [])
            all_platforms.update(platforms)
        
        has_facebook = 'facebook' in all_platforms or 'Facebook' in all_platforms
        has_instagram = 'instagram' in all_platforms or 'Instagram' in all_platforms
        
        if has_facebook and has_instagram:
            platform_score = 100
        elif has_facebook or has_instagram:
            platform_score = 50
        else:
            platform_score = 0
        
        # 5. Recorrência (simplificado no MVP: se tem variações = está testando)
        recurrence_score = min(unique_hashes / 5.0, 1.0) * 100
        
        # Score final ponderado
        final_score = (
            longevity_score * self.WEIGHT_LONGEVITY +
            volume_score * self.WEIGHT_VOLUME +
            variations_score * self.WEIGHT_VARIATIONS +
            platform_score * self.WEIGHT_PLATFORMS +
            recurrence_score * self.WEIGHT_RECURRENCE
        )
        
        return round(final_score, 2)
    
    def calculate_page_score(self, page_data: Dict) -> float:
        """
        Calcula score de uma página anunciante
        
        Args:
            page_data: {
                'offers': List[Dict],  # Lista de ofertas da página
                'total_ads': int,
                'first_seen': datetime,
                'last_seen': datetime
            }
        
        Returns:
            Score de 0 a 100
        """
        offers = page_data.get('offers', [])
        total_ads = page_data.get('total_ads', 0)
        
        if not offers or total_ads == 0:
            return 0.0
        
        # Score da página = média dos scores das ofertas + volume total
        offers_scores = [offer.get('score', 0) for offer in offers]
        avg_offer_score = sum(offers_scores) / len(offers_scores) if offers_scores else 0
        
        # Bonus por volume total
        volume_bonus = min(total_ads / 50.0, 1.0) * 20
        
        final_score = min(avg_offer_score + volume_bonus, 100.0)
        
        return round(final_score, 2)
    
    def explain_score(self, offer_data: Dict, score: float) -> Dict:
        """
        Gera explicação do score
        
        Returns:
            Dict com justificativas
        """
        ads = offer_data.get('ads', [])
        first_seen = offer_data.get('first_seen')
        last_seen = offer_data.get('last_seen')
        
        days_active = (last_seen - first_seen).days if first_seen and last_seen else 0
        unique_hashes = len(set(ad.get('hash', '') for ad in ads))
        
        all_platforms = set()
        for ad in ads:
            platforms = ad.get('platforms', [])
            all_platforms.update(platforms)
        
        return {
            'score': score,
            'days_active': days_active,
            'total_ads': len(ads),
            'variations_count': unique_hashes,
            'platforms': list(all_platforms),
            'explanation': f"{days_active} dias ativos, {len(ads)} anúncios, {unique_hashes} variações"
        }