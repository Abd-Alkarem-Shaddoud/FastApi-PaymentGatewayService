from src.application.services.payment.payment_service import PaymentService
from src.application.services.payment.strategies.payment_strategy_factory import PaymentStrategyFactory
from src.infrastructure.general.db import DbSession
from src.repository.repos.payment_repo import PaymentRepository


def get_payment_service(db: DbSession):
    return PaymentService(
        payment_repo = PaymentRepository(db),
        factory = PaymentStrategyFactory()
    )

def get_payment_repo(db: DbSession):
    return PaymentRepository(db)