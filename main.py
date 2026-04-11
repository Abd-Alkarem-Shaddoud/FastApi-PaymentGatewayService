from fastapi import FastAPI
from src.infrastructure.logging.logger import configure_logging
from api.routers import payment_router 
from api.webhooks import stripe_webhook
from src.infrastructure.general.db import Base, engine
from scalar_fastapi import get_scalar_api_reference
import logging


configure_logging()
logger = logging.getLogger(__name__)


try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")
except Exception as e:
    logger.error(f"Database initialization failed: {e}")


app = FastAPI(title="Homney API")

 
app.include_router(payment_router.router)
app.include_router(stripe_webhook.router)


@app.get("/")
async def root():
    return {"status": "ok"}


@app.get("/health", include_in_schema=False)
async def health():
    return {"status": "alive"}


@app.get("/scalar", include_in_schema=False)
async def scalar():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title='Scalar API'
    )

