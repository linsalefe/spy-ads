from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, JSON, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.session import Base


# Tabela de associação N:N entre Offer e Ad
offer_ads = Table(
    'offer_ads',
    Base.metadata,
    Column('offer_id', Integer, ForeignKey('offers.offer_id'), primary_key=True),
    Column('ad_id', String, ForeignKey('ads.ad_id'), primary_key=True)
)


class Page(Base):
    """Páginas anunciantes"""
    __tablename__ = 'pages'
    
    page_id = Column(String, primary_key=True, index=True)
    page_name = Column(String, nullable=False)
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    active_ads_count = Column(Integer, default=0)
    score = Column(Float, default=0.0)
    
    # Relacionamentos
    ads = relationship("Ad", back_populates="page")
    offers = relationship("Offer", back_populates="page")


class Ad(Base):
    """Anúncios coletados"""
    __tablename__ = 'ads'
    
    ad_id = Column(String, primary_key=True, index=True)
    page_id = Column(String, ForeignKey('pages.page_id'), nullable=False, index=True)
    
    # Textos
    bodies = Column(JSON)  # Lista de textos do body
    titles = Column(JSON)  # Lista de títulos
    all_text = Column(Text)  # Concatenação para busca
    
    # Metadata
    snapshot_url = Column(String)
    platforms = Column(JSON)  # ['facebook', 'instagram']
    start_time = Column(DateTime)
    stop_time = Column(DateTime, nullable=True)
    created_at = Column(DateTime)
    
    # Features extraídas
    hash = Column(String, index=True)  # Hash do texto normalizado
    price = Column(Float, nullable=True)
    niche = Column(String, nullable=True, index=True)
    has_checkout = Column(Boolean, default=False)
    
    # Timestamps
    collected_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    page = relationship("Page", back_populates="ads")
    offers = relationship("Offer", secondary=offer_ads, back_populates="ads")


class Offer(Base):
    """Ofertas agrupadas"""
    __tablename__ = 'offers'
    
    offer_id = Column(Integer, primary_key=True, autoincrement=True)
    page_id = Column(String, ForeignKey('pages.page_id'), nullable=False, index=True)
    page_name = Column(String)
    
    # Representação canônica
    canonical_text = Column(Text)  # Texto mais representativo
    hash = Column(String, index=True)
    
    # Features
    niche = Column(String, nullable=True, index=True)
    price_min = Column(Float, nullable=True)
    price_max = Column(Float, nullable=True)
    
    # Métricas
    score = Column(Float, default=0.0, index=True)
    days_active = Column(Integer, default=0)
    variations_count = Column(Integer, default=0)
    platforms = Column(JSON)  # ['facebook', 'instagram']
    
    # Timestamps
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    page = relationship("Page", back_populates="offers")
    ads = relationship("Ad", secondary=offer_ads, back_populates="offers")


class TermBank(Base):
    """Banco de termos de busca"""
    __tablename__ = 'term_bank'
    
    term_id = Column(Integer, primary_key=True, autoincrement=True)
    term = Column(String, nullable=False, unique=True)
    niche_hint = Column(String, nullable=True)
    enabled = Column(Boolean, default=True)
    priority = Column(Integer, default=1)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)