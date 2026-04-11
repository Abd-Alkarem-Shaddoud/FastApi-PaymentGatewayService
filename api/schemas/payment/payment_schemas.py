from typing import Literal, Optional

from pydantic import BaseModel



class Sender(BaseModel):
    type: Literal["user","platform"]
    user_id : int
    identifier: str
    pin_code: Optional[int] = None

class Beneficiary(BaseModel):
    type: Literal["user","platform"]
    user_id : int
    identifier: str


class PaymentCreate(BaseModel): 

    amount: float
    currency: str
    method: str
    sender: Sender
    beneficiary: Beneficiary
    metadata: Optional[dict] = None
    idempotency_key: Optional[str] = None


    