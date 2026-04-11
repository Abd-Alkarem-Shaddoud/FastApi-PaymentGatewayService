class TransferWorker:

    def __init__(self, repo, factory):
        self.repo = repo
        self.factory = factory

    def run(self):
        payments = self.repo.get_by_status("transfer_pending")

        for payment in payments:
            provider = self.factory.get(payment.method)

            result = provider.transfer_to_beneficiary(
                payment.amount,
                payment.beneficiary,
                payment.external_reference
            )

            if result.get("success"):
                self.repo.update_status(payment.id, "completed")