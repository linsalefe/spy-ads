from app.services.meta_client import MetaAdLibraryClient
from app.config import settings

# Teste básico
client = MetaAdLibraryClient(settings.META_ACCESS_TOKEN)

print("🔍 Testando Meta Ad Library API...")
print(f"Token configurado: {settings.META_ACCESS_TOKEN[:20]}...")

# Buscar anúncios de teste
ads = client.search_ads(
    search_terms="emagrecer",
    ad_reached_countries="BR",
    ad_active_status="ACTIVE",
    max_pages=1
)

print(f"\n✅ Sucesso! Encontrados {len(ads)} anúncios")

if ads:
    print(f"\nPrimeiro anúncio:")
    print(f"  - ID: {ads[0].get('id')}")
    print(f"  - Página: {ads[0].get('page_name')}")
    print(f"  - Texto: {ads[0].get('ad_creative_bodies', [''])[0][:100]}...")