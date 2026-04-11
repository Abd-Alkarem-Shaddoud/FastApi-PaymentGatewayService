from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    
    POSTGRES_USER: str
    POSTGRES_PASS: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_DB: str
    SECRET_KEY: str
    ALGORITHM: str 
    ACCESS_TOKEN_EXPIRE_MINUTES: int 
    # REDIS_HOST: str 
    # REDIS_PORT: int 
    UPSTASH_REDIS_REST_URL : str
    UPSTASH_REDIS_REST_TOKEN : str


    # Stripe
    STRIPE_SECRET_KEY : str
    STRIPE_WEBHOOK_SECRET: str
    STRIPE_PLATFORM_ACCOUNT_ID : str

    # API Syria
    API_SYRIA_BASE_URL : str
    API_SYRIA_KEY : str

    # Platform accounts
    PLATFORM_SHAMCASH_ADDRESS : str
    PLATFORM_SYRIATEL_GSM : int
    PLATFORM_SYRIATEL_PIN : int

    # Celery (Redis)
    CELERY_BROKER_URL : str
    CELERY_RESULT_BACKEND : str

    POLLING_INTERVAL : int

    class Config:
        env_file = ".env"

    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASS}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
