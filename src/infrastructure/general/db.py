from typing import Annotated
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker, declarative_base
from src.infrastructure.general.settings import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=False,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

DbSession = Annotated[Session,Depends(get_db)]


# src/infrastructure/general/db_async.py
# from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
# from sqlalchemy.orm import sessionmaker, declarative_base
# from src.infrastructure.general.settings import settings

# # التأكد من البروتوكول async حسب نوع DB
# # إذا كانت PostgreSQL: psycopg2 -> asyncpg
# async_database_url = settings.DATABASE_URL.replace("postgresql+psycopg2://", "postgresql+asyncpg://")

# # إنشاء محرك قاعدة بيانات async
# engine = create_async_engine(
#     async_database_url,
#     echo=False,        # طباعة SQL للتصحيح، ضع True عند الحاجة
#     pool_pre_ping=True # تحقق من صلاحية الاتصالات قبل الاستخدام
# )

# # Session factory لكل طلب
# AsyncSessionLocal = sessionmaker(
#     bind=engine,
#     class_=AsyncSession,
#     expire_on_commit=False
# )

# # Base ORM لكل النماذج
# Base = declarative_base()

# # Dependency لـ FastAPI
# async def get_db() -> AsyncSession: # type: ignore
#     async with AsyncSessionLocal() as session:
#         yield session