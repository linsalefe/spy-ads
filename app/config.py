from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Configurações da aplicação"""
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/meta_offers"
    
    # Meta API
    META_ACCESS_TOKEN: str = ""
    META_API_VERSION: str = "v18.0"
    
    # Redis (para worker)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True
    
    # Coleta
    SEARCH_COUNTRY: str = "BR"
    SEARCH_STATUS: str = "ACTIVE"
    COLLECTION_INTERVAL_HOURS: int = 6
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()