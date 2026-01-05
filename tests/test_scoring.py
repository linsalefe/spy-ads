import pytest
from datetime import datetime, timedelta
from app.services.scoring import ScoringEngine


def test_calculate_offer_score_high():
    """Testa score alto (oferta escalada)"""
    scoring = ScoringEngine()
    
    # Oferta com bons sinais
    offer_data = {
        'ads': [
            {'hash': 'hash1', 'platforms': ['facebook', 'instagram']},
            {'hash': 'hash2', 'platforms': ['facebook', 'instagram']},
            {'hash': 'hash3', 'platforms': ['facebook', 'instagram']},
            {'hash': 'hash4', 'platforms': ['facebook']},
            {'hash': 'hash5', 'platforms': ['instagram']},
        ],
        'first_seen': datetime.utcnow() - timedelta(days=45),
        'last_seen': datetime.utcnow()
    }
    
    score = scoring.calculate_offer_score(offer_data)
    
    assert score > 70, "Score deveria ser alto para oferta escalada"


def test_calculate_offer_score_low():
    """Testa score baixo (oferta nova/pequena)"""
    scoring = ScoringEngine()
    
    # Oferta com sinais fracos
    offer_data = {
        'ads': [
            {'hash': 'hash1', 'platforms': ['facebook']},
        ],
        'first_seen': datetime.utcnow() - timedelta(days=2),
        'last_seen': datetime.utcnow()
    }
    
    score = scoring.calculate_offer_score(offer_data)
    
    assert score < 50, "Score deveria ser baixo para oferta nova"


def test_calculate_page_score():
    """Testa cálculo de score de página"""
    scoring = ScoringEngine()
    
    page_data = {
        'offers': [
            {'score': 80},
            {'score': 75},
            {'score': 85}
        ],
        'total_ads': 30,
        'first_seen': datetime.utcnow() - timedelta(days=30),
        'last_seen': datetime.utcnow()
    }
    
    score = scoring.calculate_page_score(page_data)
    
    assert score > 70, "Score da página deveria ser alto"
    assert score <= 100, "Score não pode exceder 100"


def test_explain_score():
    """Testa explicação do score"""
    scoring = ScoringEngine()
    
    offer_data = {
        'ads': [
            {'hash': 'hash1', 'platforms': ['facebook']},
            {'hash': 'hash2', 'platforms': ['instagram']}
        ],
        'first_seen': datetime.utcnow() - timedelta(days=15),
        'last_seen': datetime.utcnow()
    }
    
    score = scoring.calculate_offer_score(offer_data)
    explanation = scoring.explain_score(offer_data, score)
    
    assert 'score' in explanation
    assert 'days_active' in explanation
    assert 'total_ads' in explanation
    assert explanation['days_active'] == 15