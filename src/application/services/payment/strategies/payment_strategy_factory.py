from src.application.services.payment.strategies.sham_cash_strategy import ShamCashStrategy
from src.application.services.payment.strategies.stripe_strategy import StripeStrategy
from src.application.services.payment.strategies.syriatel_cash_strategy import SyriatelCashStrategy


class PaymentStrategyFactory:

    def __init__(self):
        self.providers = {
            "stripe" : StripeStrategy(),
            "syriatelcash" : SyriatelCashStrategy(),
            "shamcash" : ShamCashStrategy(),
        }



    def get(self,method):
        if method not in self.providers:
            raise ValueError(f"Payment method {method} not supported")
        return self.providers[method]