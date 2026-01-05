import pytest
from app.services.analyzer import Analyzer


def test_normalize_text():
    """Testa normalização de texto"""
    analyzer = Analyzer()
    
    text = "  EMAGREÇA   Rápido!!!  "
    normalized = analyzer.normalize_text(text)
    
    assert normalized == "emagreca rapido"


def test_extract_price():
    """Testa extração de preço"""
    analyzer = Analyzer()
    
    # Testes com diferentes formatos
    assert analyzer.extract_price("Apenas R$ 19,90") == 19.90
    assert analyzer.extract_price("Por 97,00 reais") == 97.00
    assert analyzer.extract_price("R$ 49.90") == 49.90
    assert analyzer.extract_price("Sem preço aqui") is None
    assert analyzer.extract_price("R$ 5,00") is None  # Muito baixo
    assert analyzer.extract_price("R$ 1500,00") is None  # Muito alto


def test_detect_niche():
    """Testa detecção de nicho"""
    analyzer = Analyzer()
    
    assert analyzer.detect_niche("Como emagrecer rápido") == "emagrecimento"
    assert analyzer.detect_niche("Ganhar dinheiro online") == "dinheiro_online"
    assert analyzer.detect_niche("Curso de Python") == "cursos"
    assert analyzer.detect_niche("Bíblia sagrada") == "cristao"
    assert analyzer.detect_niche("Atividades para professores") == "materiais_professores"
    assert analyzer.detect_niche("Texto aleatório") == "outros"


def test_has_checkout_signals():
    """Testa detecção de sinais de checkout"""
    analyzer = Analyzer()
    
    assert analyzer.has_checkout_signals("Pague com PIX") is True
    assert analyzer.has_checkout_signals("Parcelado em 12x") is True
    assert analyzer.has_checkout_signals("Garantia de 7 dias") is True
    assert analyzer.has_checkout_signals("Comprar agora") is True
    assert analyzer.has_checkout_signals("Texto sem sinais") is False


def test_generate_hash():
    """Testa geração de hash"""
    analyzer = Analyzer()
    
    text1 = "Emagreça Rápido!"
    text2 = "emagreça rápido"
    text3 = "Diferente"
    
    hash1 = analyzer.generate_hash(text1)
    hash2 = analyzer.generate_hash(text2)
    hash3 = analyzer.generate_hash(text3)
    
    # Textos similares devem ter mesmo hash
    assert hash1 == hash2
    assert hash1 != hash3


def test_parse_ad():
    """Testa parsing de anúncio"""
    analyzer = Analyzer()
    
    ad_data = {
        'id': '123456',
        'page_id': 'page_123',
        'page_name': 'Teste Page',
        'ad_creative_bodies': ['Emagreça rápido por apenas R$ 19,90'],
        'ad_creative_link_titles': ['Clique aqui'],
        'publisher_platforms': ['facebook', 'instagram'],
        'ad_snapshot_url': 'https://example.com',
        'ad_delivery_start_time': '2024-01-01',
        'ad_delivery_stop_time': None,
        'ad_creation_time': '2024-01-01'
    }
    
    parsed = analyzer.parse_ad(ad_data)
    
    assert parsed['ad_id'] == '123456'
    assert parsed['price'] == 19.90
    assert parsed['niche'] == 'emagrecimento'
    assert parsed['has_checkout'] is True
    assert 'hash' in parsed


def test_group_into_offers():
    """Testa agrupamento em ofertas"""
    analyzer = Analyzer()
    
    parsed_ads = [
        {
            'ad_id': '1',
            'page_id': 'page_1',
            'hash': 'hash_a',
            'price': 19.90
        },
        {
            'ad_id': '2',
            'page_id': 'page_1',
            'hash': 'hash_a',  # Mesmo hash = mesma oferta
            'price': 19.90
        },
        {
            'ad_id': '3',
            'page_id': 'page_1',
            'hash': 'hash_b',  # Hash diferente = oferta diferente
            'price': 29.90
        }
    ]
    
    grouped = analyzer.group_into_offers(parsed_ads)
    
    # Deve ter 2 ofertas (hash_a e hash_b)
    assert len(grouped) == 2
    assert len(grouped['page_1_hash_a']) == 2
    assert len(grouped['page_1_hash_b']) == 1