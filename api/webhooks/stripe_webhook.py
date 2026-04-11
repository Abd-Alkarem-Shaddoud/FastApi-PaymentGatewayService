from fastapi import APIRouter, Depends, HTTPException, Request
from api.dependency.injection import get_payment_repo
from src.repository.repos.payment_repo import PaymentRepository
from src.Domain.models.payment import PaymentStatus
from src.infrastructure.general.settings import settings
from stripe.error import SignatureVerificationError
import stripe
import logging


router = APIRouter()
logger = logging.getLogger(__name__)
STRIPE_WEBHOOK_SECRET = settings.STRIPE_WEBHOOK_SECRET



@router.post("/webhooks/stripe", response_model=None)
async def stripe_webhook(
    req: Request,
    payment_repo: PaymentRepository = Depends(get_payment_repo)
):
    payload = await req.body()
    sig = req.headers.get("stripe-signature")
    logger.info("Stripe webhook received")

    try:
        event = stripe.Webhook.construct_event(payload, sig, STRIPE_WEBHOOK_SECRET)
    except ValueError:
        logger.error("Invalid payload")
        raise HTTPException(status_code=400, detail="Invalid payload")
    except SignatureVerificationError:
        logger.error("Signature verification failed")
        raise HTTPException(status_code=400, detail="Signature verification failed")

    event_type = event["type"]
    logger.info(f"Processing Stripe event: {event_type}")

  
    payment_intent = event["data"]["object"]
    payment_intent_id = payment_intent["id"]
    expected_ref = payment_intent_id  

    payment = payment_repo.get_payment_by_external_reference(expected_ref)

    if event_type == "payment_intent.succeeded":
        if payment:
            if payment.status != PaymentStatus.PAID:
                payment_repo.update_payment_status(payment.id, PaymentStatus.PAID)
                logger.info(f"Payment record updated to paid for reference: {expected_ref}")
            else:
                logger.info(f"Payment record already marked as paid for reference: {expected_ref}")
        else:
            logger.warning(f"No payment record found for reference: {expected_ref}")

    elif event_type == "payment_intent.payment_failed":
        if payment:
            payment_repo.update_payment_status(payment.id, PaymentStatus.FAILED)
            logger.info(f"Payment record updated to failed for reference: {expected_ref}")
        else:
            logger.warning(f"No payment record found to update to failed for reference: {expected_ref}")

    return {"status": "success"}