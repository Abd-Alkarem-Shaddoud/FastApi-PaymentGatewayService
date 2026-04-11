from sqlalchemy import JSON, Column, DateTime, Float, Integer, String
from sqlmodel import func
from src.infrastructure.general.db import Base


class PaymentStatus :
    CREATED = "created"
    PENDING = "pending"
    REQUIRES_ACTION = "requires_action"
    PROCESSING = "processing"
    PAID = "paid"
    TRANSFER_PENDING = "transfer_pending"
    TRANSFERRED = "transferred"
    COMPLETED = "completed"
    FAILED = "failed"


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    sender = Column(JSON, nullable=False)
    beneficiary = Column(JSON, nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String, nullable=False)
    method = Column(String, nullable=False)
    status = Column(String, nullable=False, default=PaymentStatus.CREATED)
    external_reference = Column(String, nullable=True)
    retry_count = Column(Integer, default=0)
    idempotency_key = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime(timezone = True) , server_default= func.now())