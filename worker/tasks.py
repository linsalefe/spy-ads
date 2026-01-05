import logging
from datetime import datetime
from typing import List
from app.db.session import SessionLocal
from app.db.models import Page, Ad, Offer, TermBank, offer_ads
from app.services.meta_client import MetaAdLibraryClient
from app.services.analyzer import Analyzer
from app.services.scoring import ScoringEngine
from app.config import settings

logger = logging.getLogger(__name__)


def collect_ads_task(search_terms: List[str] = None):
    """
    Task: Coletar anúncios da Meta Ad Library
    """
    db = SessionLocal()
    
    try:
        # Se não passar termos, busca do banco
        if not search_terms:
            terms_query = db.query(TermBank).filter(TermBank.enabled == True).all()
            search_terms = [t.term for t in terms_query]
        
        if not search_terms:
            logger.warning("No search terms found")
            return
        
        logger.info(f"Starting collection for {len(search_terms)} terms")
        
        # Cliente Meta
        client = MetaAdLibraryClient(settings.META_ACCESS_TOKEN)
        analyzer = Analyzer()
        
        total_collected = 0
        
        for term in search_terms:
            logger.info(f"Collecting ads for term: {term}")
            
            # Buscar ads
            ads_data = client.search_ads(
                search_terms=term,
                ad_reached_countries=settings.SEARCH_COUNTRY,
                ad_active_status=settings.SEARCH_STATUS,
                max_pages=5  # Limitar no MVP
            )
            
            logger.info(f"Found {len(ads_data)} ads for term '{term}'")
            
            # Processar cada ad individualmente
            for ad_data in ads_data:
                try:
                    # Parse
                    parsed = analyzer.parse_ad(ad_data)
                    
                    # Salvar/atualizar página
                    page = db.query(Page).filter(Page.page_id == parsed['page_id']).first()
                    if not page:
                        page = Page(
                            page_id=parsed['page_id'],
                            page_name=parsed['page_name'],
                            first_seen=datetime.utcnow()
                        )
                        db.add(page)
                    else:
                        page.last_seen = datetime.utcnow()
                        page.page_name = parsed['page_name']  # Atualizar nome se mudou
                    
                    # Salvar/atualizar ad
                    ad = db.query(Ad).filter(Ad.ad_id == parsed['ad_id']).first()
                    if not ad:
                        ad = Ad(
                            ad_id=parsed['ad_id'],
                            page_id=parsed['page_id'],
                            bodies=parsed['bodies'],
                            titles=parsed['titles'],
                            all_text=parsed['all_text'],
                            snapshot_url=parsed['snapshot_url'],
                            platforms=parsed['platforms'],
                            start_time=parsed['start_time'],
                            stop_time=parsed['stop_time'],
                            created_at=parsed['created_at'],
                            hash=parsed['hash'],
                            price=parsed['price'],
                            niche=parsed['niche'],
                            has_checkout=parsed['has_checkout']
                        )
                        db.add(ad)
                        total_collected += 1
                    else:
                        # Atualizar campos
                        ad.stop_time = parsed['stop_time']
                        ad.updated_at = datetime.utcnow()
                    
                    # Commit a cada ad para evitar duplicação
                    db.commit()
                    
                except Exception as e:
                    logger.error(f"Error processing ad {ad_data.get('id')}: {e}")
                    db.rollback()
                    continue
        
        logger.info(f"Collection completed: {total_collected} new ads")
        return total_collected
        
    except Exception as e:
        logger.error(f"Error in collect_ads_task: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def analyze_and_group_task():
    """
    Task: Analisar ads e agrupar em ofertas
    """
    db = SessionLocal()
    
    try:
        logger.info("Starting analyze and group task")
        
        # Buscar todos os ads
        ads = db.query(Ad).all()
        
        if not ads:
            logger.warning("No ads to analyze")
            return
        
        analyzer = Analyzer()
        
        # Converter para formato esperado
        parsed_ads = []
        for ad in ads:
            parsed_ads.append({
                'ad_id': ad.ad_id,
                'page_id': ad.page_id,
                'page_name': db.query(Page).filter(Page.page_id == ad.page_id).first().page_name,
                'hash': ad.hash,
                'price': ad.price,
                'niche': ad.niche,
                'platforms': ad.platforms,
                'start_time': ad.start_time,
                'stop_time': ad.stop_time
            })
        
        # Agrupar em ofertas
        grouped = analyzer.group_into_offers(parsed_ads)
        
        logger.info(f"Grouped {len(ads)} ads into {len(grouped)} offers")
        
        # Salvar ofertas
        for offer_key, ads_list in grouped.items():
            page_id = ads_list[0]['page_id']
            page_name = ads_list[0]['page_name']
            
            # Buscar ou criar oferta
            offer = db.query(Offer).filter(
                Offer.page_id == page_id,
                Offer.hash == ads_list[0]['hash']
            ).first()
            
            if not offer:
                # Criar nova oferta
                prices = [ad['price'] for ad in ads_list if ad['price']]
                all_platforms = set()
                for ad in ads_list:
                    if ad['platforms']:
                        all_platforms.update(ad['platforms'])
                
                offer = Offer(
                    page_id=page_id,
                    page_name=page_name,
                    canonical_text=ads_list[0].get('all_text', ''),
                    hash=ads_list[0]['hash'],
                    niche=ads_list[0]['niche'],
                    price_min=min(prices) if prices else None,
                    price_max=max(prices) if prices else None,
                    variations_count=len(ads_list),
                    platforms=list(all_platforms),
                    first_seen=min([ad['start_time'] for ad in ads_list if ad['start_time']]) if any(ad['start_time'] for ad in ads_list) else datetime.utcnow()
                )
                db.add(offer)
                db.flush()  # Para obter o offer_id
            
            # Associar ads à oferta
            for ad_data in ads_list:
                ad = db.query(Ad).filter(Ad.ad_id == ad_data['ad_id']).first()
                if ad and ad not in offer.ads:
                    offer.ads.append(ad)
            
            offer.variations_count = len(offer.ads)
            offer.last_seen = datetime.utcnow()
        
        db.commit()
        logger.info("Analyze and group completed")
        
    except Exception as e:
        logger.error(f"Error in analyze_and_group_task: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def calculate_scores_task():
    """
    Task: Calcular scores de ofertas e páginas
    """
    db = SessionLocal()
    
    try:
        logger.info("Starting score calculation")
        
        scoring = ScoringEngine()
        
        # Calcular score de ofertas
        offers = db.query(Offer).all()
        
        for offer in offers:
            # Preparar dados
            ads_data = []
            for ad in offer.ads:
                ads_data.append({
                    'hash': ad.hash,
                    'platforms': ad.platforms
                })
            
            # Calcular dias ativos
            if offer.first_seen and offer.last_seen:
                days_active = (offer.last_seen - offer.first_seen).days
            else:
                days_active = 0
            
            offer.days_active = days_active
            
            offer_data = {
                'ads': ads_data,
                'first_seen': offer.first_seen,
                'last_seen': offer.last_seen
            }
            
            score = scoring.calculate_offer_score(offer_data)
            offer.score = score
        
        # Calcular score de páginas
        pages = db.query(Page).all()
        
        for page in pages:
            page_offers = db.query(Offer).filter(Offer.page_id == page.page_id).all()
            total_ads = db.query(Ad).filter(Ad.page_id == page.page_id).count()
            
            page.active_ads_count = total_ads
            
            page_data = {
                'offers': [{'score': o.score} for o in page_offers],
                'total_ads': total_ads,
                'first_seen': page.first_seen,
                'last_seen': page.last_seen
            }
            
            score = scoring.calculate_page_score(page_data)
            page.score = score
        
        db.commit()
        logger.info(f"Score calculation completed for {len(offers)} offers and {len(pages)} pages")
        
    except Exception as e:
        logger.error(f"Error in calculate_scores_task: {e}")
        db.rollback()
        raise
    finally:
        db.close()