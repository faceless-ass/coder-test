from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/crm_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Security
    SECRET_KEY: str = "your-super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # AdsPower API
    ADSPOWER_API_URL: str = "https://api.adspower.com"
    ADSPOWER_API_KEY: str = ""
    
    # Fastmail API
    FASTMAIL_API_URL: str = "https://api.fastmail.com"
    FASTMAIL_API_KEY: str = ""
    FASTMAIL_EMAIL: str = ""
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Application
    APP_NAME: str = "CRM FB AdsPower"
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
