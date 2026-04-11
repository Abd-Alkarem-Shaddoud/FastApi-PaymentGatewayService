from src.application.interfaces.payment.strategies.payment_strategy_interface import PaymentStrategyInterface
from stripe.error import AuthenticationError, InvalidRequestError, StripeError
from src.infrastructure.general.settings import settings
import stripe
import logging


stripe.api_key = settings.STRIPE_SECRET_KEY
logger = logging.getLogger(__name__)

class StripeStrategy(PaymentStrategyInterface):


    def process_payment(self, data: dict):

        try: 
            amount = data["amount"]
            currency = data["currency"].lower()
            beneficiary_identifier = data["beneficiary"]["identifier"]
            matadata = data.get("metadata",{})
            idempotency_key = data.get("idempotency_key")

            intent = stripe.PaymentIntent.create(
                amount=int(amount * 100),  # Stripe expects amount in cents
                currency=currency,
                transfer_data= {"destination": beneficiary_identifier},
                metadata= matadata,
                idempotency_key= idempotency_key
            )
            logger.debug(f"Creating PaymentIntent: amount={amount}, currency={currency}, destination={beneficiary_identifier}")

            return {
                "success": True,
                "payment_intent_id": intent.id,
                "client_secret": intent.client_secret
            }
       
        except InvalidRequestError as e:
            logger.error(f"Invalid Request Error : {e.user_message or str(e)}")
            return {
                "success" : False,
                "error" : e.user_message or str(e)
            }
        
        except AuthenticationError as e :
            logger.error(f"Authentication Error : {e.user_message or str(e)}")
            return {
                "success" : False,
                "error" : e.user_message or str(e)
            }
        
        except StripeError as e :
            logger.error(f"Stripe Error : {e.user_message or str(e)}")
            return {
                "success" : False,
                "error" : e.user_message or str(e)
            }
        
        except Exception as e :
            logger.error(f"Unexpected Error : {str(e)}")
            return {
                "success" : False,
                "error": "Unexpected Error while creating stripe payment intent"
            }
        

    def verify_payment(self, payment_id: str) -> bool:
        try :
            intent = stripe.PaymentIntent.retrieve(payment_id)

            return {
                "success" : intent.status == "succeeded",
                "status" : intent.status
            }
        
        except InvalidRequestError as e:
            logger.error(f"Invalid Request Error : {e.user_message or str(e)}")
            return {
                "success" : False,
                "error" : e.user_message or str(e)
            }
        
        except AuthenticationError as e :
            logger.error(f"Authentication Error : {e.user_message or str(e)}")
            return {
                "success" : False,
                "error" : e.user_message or str(e)
            }
        except StripeError as e :
            logger.error(f"Stripe Error : {e.user_message or str(e)}")
            return {
                "success" : False,
                "error" : e.user_message or str(e)
            }
        

    def transfer_to_beneficiary(self, amount: float, beneficiary_identifier: str, source_transaction_id: str) -> dict:
        transfer = stripe.Transfer.create(
            amount=int(amount * 100),
            currency="usd",
            destination=beneficiary_identifier,
            source_transaction=source_transaction_id
        )
        return {"success": True, "transfer_id": transfer.id}