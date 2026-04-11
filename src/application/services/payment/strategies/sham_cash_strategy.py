from src.application.services.payment.strategies.base_payment_strategy import BasePaymentStrategy




class ShamCashStrategy(BasePaymentStrategy):
    def process_payment(self, data: dict):
        # لا حاجة لاستدعاء API
        return {
            "success": True,
            "instructions": f"Transfer {data['amount']} {data['currency']} to {data['beneficiary']['identifier']}"
        }

    def verify_payment(self, payment_reference: str, **kwargs):
        account_address = kwargs.get("account_address") or kwargs.get("beneficiary", {}).get("identifier")
        if not account_address:
            return {"success": False, "error": "Missing account_address for ShamCash"}
        result = self._api_request("GET", params={
            "resource": "shamcash",
            "action": "find_tx",
            "tx": payment_reference,
            "account_address": account_address
        })
        if not result["success"]:
            return result
        return {"success": result["data"].get("data", {}).get("found", False)}

    def transfer_to_beneficiary(self, amount, beneficiary_identifier, source_transaction_id):
        return {"success": False, "error": "Transfer not implemented for ShamCash"}