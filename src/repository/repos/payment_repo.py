from src.Domain.models.payment import Payment, PaymentStatus
from sqlalchemy.sql import cast, func
from sqlalchemy import Integer



class PaymentRepository:
    def __init__(self, db):
        self.db = db


    def create (self, payment_record: dict):

        with self.db.begin():
            if payment_record.get("idempotency_key"):
                try:
                    existing_users_id = func.json_extract_path_text(Payment.sender, "user_id") 
                    existing_payment = ( 
                    self.db.query(Payment).filter(
                    cast(existing_users_id, Integer) == payment_record["sender"]["user_id"],
                    Payment.idempotency_key == payment_record["idempotency_key"],
                    Payment.method == payment_record["method"],
                    Payment.amount == payment_record["amount"],
                    ).first() )

                    if existing_payment:
                        return existing_payment
                except Exception as e:
                    print(f"Error checking existing payment: {e}")
                    raise  

            new_payment = Payment(**payment_record)
            self.db.add(new_payment)
            return new_payment
        

    def get_by_idempotency_key(self, idempotency_key: str):
        with self.db.begin():
            return self.db.query(Payment).filter(Payment.idempotency_key == idempotency_key).first()
        
        
    def get_payment_by_id(self, payment_id: int) -> Payment | None:
        return self.db.query(Payment).filter(Payment.id == payment_id).first()


    def get_payment_by_external_reference(self, external_reference: str):
        self.db.rollback()  
        with self.db.begin():
            return self.db.query(Payment).filter(Payment.external_reference == external_reference).first()

    def update_payment_status(self, payment_id: int, status: PaymentStatus):
        self.db.rollback()
        with self.db.begin():
            self.db.query(Payment).filter(Payment.id == payment_id).update({"status": status})