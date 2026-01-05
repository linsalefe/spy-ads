import re
import hashlib
from typing import List, Dict, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class Analyzer:
    """Análise e processamento de anúncios"""
    
    # Padrões de preço brasileiros
    PRICE_PATTERNS = [
        r'R\$\s*(\d+)[,.](\d{2})',  # R$ 19,90 ou R$ 19.90
        r'(\d+)[,.](\d{2})\s*reais',  # 19,90 reais
        r'por\s*(\d+)[,.](\d{2})',  # por 19,90
        r'apenas\s*(\d+)[,.](\d{2})',  # apenas 19,90
    ]
    
    # Termos de checkout/conversão
    CHECKOUT_TERMS = [
        'pix', 'boleto', '12x', 'parcelado', 'garantia', 
        'acesso imediato', 'comprar agora', 'garantia de',
        'dias de garantia', 'clique aqui', 'saiba mais',
        'desconto', 'promoção', 'oferta'
    ]
    
    # Nichos comuns
    NICHE_KEYWORDS = {
        'emagrecimento': ['emagrecer', 'perder peso', 'queimar gordura', 'dieta'],
        'dinheiro_online': ['ganhar dinheiro', 'renda extra', 'trabalhar em casa', 'afiliado'],
        'relacionamento': ['conquistar', 'relacionamento', 'amor', 'sedução'],
        'beleza': ['cabelo', 'pele', 'unhas', 'maquiagem', 'skincare'],
        'saude': ['saúde', 'diabetes', 'pressão alta', 'dor'],
        'cursos': ['curso', 'treinamento', 'aprenda', 'método'],
        'cristao': ['bíblia', 'jesus', 'deus', 'fé', 'oração', 'evangelho', 'cristão', 'igreja', 'pastor', 'ministério'],
        'materiais_professores': ['professor', 'professora', 'atividades', 'plano de aula', 'educação infantil', 'alfabetização', 'bncc', 'pedagógico']
    }
    
    def normalize_text(self, text: str) -> str:
        """Normaliza texto para comparação"""
        if not text:
            return ""
        text = text.lower().strip()
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\w\s]', '', text)
        return text
    
    def extract_price(self, text: str) -> Optional[float]:
        """Extrai preço do texto"""
        if not text:
            return None
        
        for pattern in self.PRICE_PATTERNS:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                reais = match.group(1)
                centavos = match.group(2)
                price = float(f"{reais}.{centavos}")
                
                # Filtrar preços muito baixos ou muito altos (fora do range low ticket)
                if 9.90 <= price <= 997.00:
                    return price
        
        return None
    
    def detect_niche(self, text: str) -> Optional[str]:
        """Detecta nicho baseado em keywords"""
        if not text:
            return None
        
        text_lower = text.lower()
        
        for niche, keywords in self.NICHE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return niche
        
        return 'outros'
    
    def has_checkout_signals(self, text: str) -> bool:
        """Verifica se tem sinais de checkout"""
        if not text:
            return False
        
        text_lower = text.lower()
        return any(term in text_lower for term in self.CHECKOUT_TERMS)
    
    def generate_hash(self, text: str) -> str:
        """Gera hash para deduplicação"""
        normalized = self.normalize_text(text)
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def parse_ad(self, ad_data: Dict) -> Dict:
        """Processa um anúncio e extrai features"""
        # Concatenar todos os textos
        bodies = ad_data.get('ad_creative_bodies', [])
        titles = ad_data.get('ad_creative_link_titles', [])
        all_text = ' '.join(bodies + titles)
        
        # Extrair features
        price = self.extract_price(all_text)
        niche = self.detect_niche(all_text)
        has_checkout = self.has_checkout_signals(all_text)
        text_hash = self.generate_hash(all_text)
        
        # Plataformas
        platforms = ad_data.get('publisher_platforms', [])
        
        return {
            'ad_id': ad_data.get('id'),
            'page_id': ad_data.get('page_id'),
            'page_name': ad_data.get('page_name'),
            'bodies': bodies,
            'titles': titles,
            'all_text': all_text,
            'price': price,
            'niche': niche,
            'has_checkout': has_checkout,
            'hash': text_hash,
            'platforms': platforms,
            'snapshot_url': ad_data.get('ad_snapshot_url'),
            'start_time': ad_data.get('ad_delivery_start_time'),
            'stop_time': ad_data.get('ad_delivery_stop_time'),
            'created_at': ad_data.get('ad_creation_time')
        }
    
    def group_into_offers(self, parsed_ads: List[Dict]) -> Dict[str, List[Dict]]:
        """Agrupa anúncios em ofertas (por hash + page_id)"""
        offers = {}
        
        for ad in parsed_ads:
            # Chave: page_id + hash (anúncios similares da mesma página = mesma oferta)
            offer_key = f"{ad['page_id']}_{ad['hash']}"
            
            if offer_key not in offers:
                offers[offer_key] = []
            
            offers[offer_key].append(ad)
        
        logger.info(f"Grouped {len(parsed_ads)} ads into {len(offers)} offers")
        return offers