from src.application.services.payment.strategies.base_payment_strategy import BasePaymentStrategy




class SyriatelCashStrategy(BasePaymentStrategy):

    def process_payment(self, data: dict):

        try :
            payload ={
                "gsm" : data["sender"]["identifier"],
                "to_gsm": data["beneficiary"]["identifier"],
                "amount": data["amount"],
                "pin_code": data["sender"].get("pin_code")
            }
            
            result = self._api_request(
            "POST",
            params={"resource": "syriatel", "action": "transfer_cash"},
            data=payload)

            if not result["success"]:
                return {"success": False, "error": result["error"]}
            response_data = result["data"]
            return {
                "success": response_data.get("success", False),
                "billcode": response_data.get("data",{}).get("billcode")
            }

        except Exception as e:
            return {"success": False, "error": str(e)}



    def verify_payment(self, payment_reference: str, **kwargs):

        sender = kwargs.get("sender")
        if not sender:
            return {"success": False, "error": "Missing sender info"}
        
        result = self._api_request(
            "GET",
            params={
                "resource": "syriatel",
                "action": "find_tx",
                "tx": payment_reference,
                "gsm": sender["identifier"]
            }
        )

        if not result["success"]:
            return {"success": False, "error": result["error"]}
        
        data = result["data"]
        return {
            "found": data.get("data",{}).get("found", False),
            "transaction": data.get("data",{}).get("transaction")   
        }


    def transfer_to_beneficiary(self, amount, beneficiary_identifier, source_transaction_id):
        return {"success": False, "error": "Transfer not implemented for SyriatelCash"}
