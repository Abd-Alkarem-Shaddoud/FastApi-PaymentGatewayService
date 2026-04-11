from src.application.interfaces.payment.strategies.payment_strategy_interface import PaymentStrategyInterface


class SyriatelCashStrategy(PaymentStrategyInterface):


    def process_payment(self, payload):
        pass