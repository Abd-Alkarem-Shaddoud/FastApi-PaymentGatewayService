import logging
import stat
from src.application.services.payment.payment_service import PaymentService
from api.schemas.payment.payment_schemas import PaymentCreate
from api.dependency.injection import get_payment_service
from fastapi import APIRouter, Depends, HTTPException


router = APIRouter(prefix="/payment", tags=["Payment"])

logger = logging.getLogger(__name__)


@router.post("/pay")
async def pay(payload: PaymentCreate,
service: PaymentService = Depends(get_payment_service)):
    
    try :
        sender = payload.sender.model_dump()
        beneficiary = payload.beneficiary.model_dump()

        data = {
            "amount": payload.amount, 
            "currency": payload.currency, 
            "method": payload.method,
            "sender": sender,
            "beneficiary": beneficiary,
            "metadata": payload.metadata,
            "idempotency_key": payload.idempotency_key
        }

        payment,extra = service.create_payment(data)
        logger.info(f"Payment created successfully with ID: {payment.id}")

        response_data = {
            "id": payment.id,
            "status": payment.status,
            "method": payment.method,
            "external_reference": payment.external_reference,
            **extra
        }
        return response_data
    
    except Exception as e:
        logger.error(f"Error processing payment: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    



# @router.get("stripe/{payment_id}/status", response_model=PaymentStatusResponse)
# def get_payment_status(
#     payment_id: int,
#     service: PaymentService = Depends(get_payment_service)
# ):
    
#     try:
#         result = service.get_payment_status(payment_id)
#         return result
#     except ValueError as e:
#         logger.warning(f"Status check error: {e}")
#         raise HTTPException(status_code=stat.HTTP_404_NOT_FOUND, detail=str(e))
#     except Exception as e:
#         logger.exception("Unexpected error during status check")
#         raise HTTPException(
#             status_code=stat.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail="An unexpected error occurred."
#         )


@router.get("/by-reference/{external_ref:path}/status")
def get_status_by_external_ref(external_ref: str,
service: PaymentService = Depends(get_payment_service)):
    
    payment = service.payment_repo.get_payment_by_external_reference(external_ref)
    if not payment:
        raise HTTPException(404)
    return {"status": payment.status}