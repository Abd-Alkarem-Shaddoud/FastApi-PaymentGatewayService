from ast import Dict
from typing import Any

from src.Domain.models.payment import PaymentStatus
from fastapi import HTTPException
import logging
import uuid


logger = logging.getLogger(__name__)

class PaymentService:
    def __init__(self, payment_repo, factory):
        self.payment_repo = payment_repo
        self.factory = factory
        self.METHOD_STATUS_MAPPING = {
            "stripe" : PaymentStatus.PENDING
        }


    def create_payment(self,data): 

        required = ["amount","currency","method","sender","beneficiary","metadata"]
        for f in required:
            if f not in data:
                raise HTTPException(status_code=400, detail=f"Missing required field: {f}")

        if data["idempotency_key"]:
            existing = self.payment_repo.get_by_idempotency_key(data["idempotency_key"])
            if existing:
                return existing
        else:
            data["idempotency_key"] = str(uuid.uuid4())


        strategy = self.factory.get(data["method"])

        result = strategy.process_payment(data)

        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        

        external_ref = None 
        if data["method"] == "stripe" :
            external_ref = f"{result.get('payment_intent_id')}"
        elif data["method"] == "syriatelcash" :
            external_ref = f"{result.get('billcode')}"

        payment_record = {
            "sender": data["sender"],
            "beneficiary": data["beneficiary"],
            "amount": data["amount"],
            "currency": data["currency"],
            "method": data["method"],
            "status": self.METHOD_STATUS_MAPPING[data["method"]],
            "external_reference": external_ref,
            "metadata": data.get("metadata",{}),
            "idempotency_key": data["idempotency_key"]
        }

        logger.debug(f"Creating payment record in DB: {payment_record}")
        payment = self.payment_repo.create(payment_record)
        logger.info(f"Payment record created with ID: {payment.id}")

        extra = {}
        if data["method"] == "stripe" :
            extra["client_secret"] = result.get("client_secret")
        if data["method"] == "syriatel" :
            extra["billcode"] = result.get("billcode")
        
        return payment, extra
    



    def get_payment_status(self, payment_id: int) -> dict[str, Any]:
  
        payment = self.payment_repo.get_payment_by_id(payment_id)
        if not payment:
            raise ValueError("Payment not found")
        
        return {
            "id": payment.id,
            "status": payment.status,
            "amount": payment.amount,
            "currency": payment.currency,
            "method": payment.method,
            "external_reference": payment.external_reference,
            "created_at": payment.created_at.isoformat() if payment.created_at else None
        }