from abc import ABC, abstractmethod
from typing import Dict, Any

class PaymentStrategyInterface(ABC):
    """
    Unified interface for all payment strategies.
    Every payment provider (Stripe, SyriatelCash, ShamCash, etc.) must implement these methods.
    """

    @abstractmethod
    def process_payment(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a new payment (create or execute a payment transaction).

        Args:
            data: Dictionary containing payment details:
                - amount (float): payment amount
                - currency (str): currency code (e.g., 'usd', 'syp')
                - sender (dict): sender information (e.g., {'type': 'user', 'user_id': 101, 'identifier': ...})
                - beneficiary (dict): beneficiary information
                - metadata (dict, optional): additional metadata
                - idempotency_key (str, optional): idempotency key to prevent duplicate payments

        Returns:
            Dictionary containing:
                - success (bool): whether the payment was successfully created/processed
                - payment_intent_id or billcode or instructions (depends on provider)
                - client_secret (for Stripe if applicable)
                - error (str, only if success is False)
        """
        pass

    @abstractmethod
    def verify_payment(self, payment_reference: str, **kwargs) -> Dict[str, Any]:
        """
        Verify the status of a previously created payment.

        Args:
            payment_reference: External reference/ID of the payment (e.g., Stripe PaymentIntent ID, transaction number)
            **kwargs: Additional provider-specific parameters (e.g., sender info, account_address)

        Returns:
            Dictionary containing:
                - success (bool): True if the payment is successful/paid, False otherwise
                - status (str, optional): textual status (e.g., 'succeeded', 'failed')
                - transaction (dict, optional): full transaction details if needed
                - error (str, only if verification failed)
        """
        pass

    @abstractmethod
    def transfer_to_beneficiary(self, amount: float, beneficiary_identifier: str, source_transaction_id: str) -> Dict[str, Any]:
        """
        Transfer funds to the final beneficiary (specific to some providers, e.g., Stripe transfers).

        Args:
            amount: Amount to transfer
            beneficiary_identifier: Identifier of the beneficiary (e.g., Stripe account ID)
            source_transaction_id: ID of the source payment transaction

        Returns:
            Dictionary containing:
                - success (bool): True if transfer was initiated/successful
                - transfer_id (str, optional): ID of the transfer
                - error (str, only if success is False)
        """
        pass