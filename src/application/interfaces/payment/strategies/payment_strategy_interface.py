

from abc import ABC, abstractmethod


class PaymentStrategyInterface(ABC):


    @abstractmethod
    def process_payment(self,payload):
        pass